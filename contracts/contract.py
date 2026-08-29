# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
from dataclasses import dataclass
import json
ERR='[EXPECTED]'
def clean(v,n=1800): return str(v or '').strip()[:n]
def counterseal_gate(rs,ins,accepts,passes,exceptions):
 if not rs or not ins:return 'AWAITING_SIGNATURES'
 if not accepts or not passes or exceptions:return 'BLOCKED'
 return 'COUNTERSEALED'
@allow_storage
@dataclass
class Pact:
 id:str;issuer:str;recipient:str;inspector:str;subject:str;obligations:str;delivery_hash:str;recipient_statement:str;inspector_statement:str;status:str;seq:u256
@allow_storage
@dataclass
class Verdict:
 pact_id:str;gate:str;satisfied:str;exceptions:str;rationale:str;confidence:u256;issuer:str;recipient:str;inspector:str
class Counterseal(gl.Contract):
 pacts:TreeMap[str,Pact];verdicts:TreeMap[str,Verdict];order:DynArray[str];count:u256
 def __init__(self):self.count=u256(0)
 def _pact(self,i):
  try:return self.pacts[i]
  except Exception:raise gl.vm.UserError(f'{ERR} Pact not found')
 @gl.public.view
 def get_pact(self,i:str)->dict:
  p=self._pact(i);return {'id':p.id,'issuer':p.issuer,'recipient':p.recipient,'inspector':p.inspector,'subject':p.subject,'obligations':json.loads(p.obligations),'deliveryHash':p.delivery_hash,'recipientStatement':p.recipient_statement,'inspectorStatement':p.inspector_statement,'status':p.status,'seq':int(p.seq)}
 @gl.public.view
 def get_verdict(self,i:str)->dict:
  try:v=self.verdicts[i]
  except Exception:raise gl.vm.UserError(f'{ERR} Verdict not found')
  return {'pactId':v.pact_id,'gate':v.gate,'satisfied':json.loads(v.satisfied),'exceptions':json.loads(v.exceptions),'rationale':v.rationale,'confidence':int(v.confidence),'issuer':v.issuer,'recipient':v.recipient,'inspector':v.inspector}
 @gl.public.view
 def get_pacts_page(self,offset:u256,limit:u256)->dict:
  s=int(offset);return {'items':[self.get_pact(self.order[i]) for i in range(s,min(s+min(int(limit),30),int(self.count)))],'total':int(self.count)}
 @gl.public.write
 def open_pact(self,pact_id:str,recipient:str,inspector:str,subject:str,obligations:list[str],delivery_hash:str)->None:
  pact_id=clean(pact_id,64);recipient=clean(recipient,44).lower();inspector=clean(inspector,44).lower();issuer=gl.message.sender_address.as_hex.lower();obligations=[clean(x,360) for x in obligations[:12] if len(clean(x,360))>=8];delivery_hash=clean(delivery_hash,100)
  if not pact_id or len(clean(subject,220))<10 or len(obligations)<2:raise gl.vm.UserError(f'{ERR} Complete pact required')
  if not recipient.startswith('0x') or not inspector.startswith('0x'):raise gl.vm.UserError(f'{ERR} Named recipient and inspector required')
  if len({issuer,recipient,inspector})!=3:raise gl.vm.UserError(f'{ERR} Issuer, recipient, and inspector must be independent')
  if not delivery_hash.startswith('sha256:') or len(delivery_hash)<20:raise gl.vm.UserError(f'{ERR} Immutable delivery hash required')
  try:self.pacts[pact_id];raise gl.vm.UserError(f'{ERR} Pact already exists')
  except gl.vm.UserError:raise
  except Exception:pass
  self.pacts[pact_id]=Pact(pact_id,issuer,recipient,inspector,clean(subject,220),json.dumps(obligations,separators=(',',':')),delivery_hash,'','','AWAITING_RECIPIENT',self.count);self.order.append(pact_id);self.count+=u256(1)
 @gl.public.write
 def sign_receipt(self,pact_id:str,accepts:bool,received_hash:str,exceptions:list[str])->None:
  p=self._pact(pact_id);sender=gl.message.sender_address.as_hex.lower()
  if sender!=p.recipient:raise gl.vm.UserError(f'{ERR} Only the named recipient may sign')
  if p.recipient_statement:raise gl.vm.UserError(f'{ERR} Recipient statement already frozen')
  p.recipient_statement=json.dumps({'accepts':bool(accepts),'receivedHash':clean(received_hash,100),'exceptions':[clean(x,300) for x in exceptions[:12] if clean(x,300)],'signer':sender},separators=(',',':'),sort_keys=True);p.status='AWAITING_INSPECTOR';self.pacts[pact_id]=p
 @gl.public.write
 def sign_inspection(self,pact_id:str,passes:bool,observed_hash:str,findings:list[str])->None:
  p=self._pact(pact_id);sender=gl.message.sender_address.as_hex.lower()
  if sender!=p.inspector:raise gl.vm.UserError(f'{ERR} Only the named inspector may sign')
  if not p.recipient_statement:raise gl.vm.UserError(f'{ERR} Recipient must sign first')
  if p.inspector_statement:raise gl.vm.UserError(f'{ERR} Inspection already frozen')
  p.inspector_statement=json.dumps({'passes':bool(passes),'observedHash':clean(observed_hash,100),'findings':[clean(x,300) for x in findings[:12] if clean(x,300)],'signer':sender},separators=(',',':'),sort_keys=True);p.status='READY_FOR_COUNCIL';self.pacts[pact_id]=p
 @gl.public.write
 def convene_counterseal(self,pact_id:str)->None:
  p=self._pact(pact_id)
  if p.status!='READY_FOR_COUNCIL':raise gl.vm.UserError(f'{ERR} Both independent statements required')
  obligations=json.loads(p.obligations);recipient=json.loads(p.recipient_statement);inspector=json.loads(p.inspector_statement);delivery_hash=p.delivery_hash
  def evaluate():
   exceptions=list(recipient['exceptions'])+list(inspector['findings'])
   if recipient['receivedHash']!=delivery_hash:exceptions.append('RECIPIENT_HASH_MISMATCH')
   if inspector['observedHash']!=delivery_hash:exceptions.append('INSPECTOR_HASH_MISMATCH')
   gate=counterseal_gate(True,True,recipient['accepts'],inspector['passes'],exceptions);satisfied=list(obligations) if gate=='COUNTERSEALED' else [];rationale='Three bound wallets signed the same immutable delivery and every frozen obligation passed.' if gate=='COUNTERSEALED' else 'A refusal, inspection finding, or delivery-hash mismatch blocked the counterseal.'
   return json.dumps({'gate':gate,'satisfied':satisfied,'exceptions':sorted(set(exceptions)),'rationale':rationale,'confidence':100},separators=(',',':'),sort_keys=True)
  r=json.loads(gl.eq_principle.strict_eq(evaluate));p.status=r['gate'];self.pacts[pact_id]=p;self.verdicts[pact_id]=Verdict(pact_id,r['gate'],json.dumps(r['satisfied']),json.dumps(r['exceptions']),r['rationale'],u256(r['confidence']),p.issuer,p.recipient,p.inspector)
