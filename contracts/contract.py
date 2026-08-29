# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
from dataclasses import dataclass
import json
ERR='[EXPECTED]'
def clean(v,n=1800):return str(v or '').strip()[:n]
def dump(v):return json.dumps(list(v),separators=(',',':'))
def load(v):
 try:return json.loads(v or '[]')
 except Exception:return []
def custody_gate(missing,mismatched,manifest_ok,attestation_ok):
 if not manifest_ok or not attestation_ok or mismatched:return 'DISPUTED'
 return 'GAP' if missing else 'RECEIVED'
@allow_storage
@dataclass
class Transfer:
 id:str;origin:str;destination:str;title:str;manifest_url:str;requirements:str;attestation_url:str;status:str;owner:str;seq:u256
@allow_storage
@dataclass
class Receipt:
 transfer_id:str;status:str;missing:str;mismatched:str;verified:str;rationale:str;confidence:u256;origin_wallet:str;recipient_wallet:str;manifest_snapshot:str;attestation_snapshot:str
class CustodyAtlas(gl.Contract):
 transfers:TreeMap[str,Transfer];receipts:TreeMap[str,Receipt];order:DynArray[str];count:u256
 def __init__(self):self.count=u256(0)
 def _get(self,i):
  try:return self.transfers[i]
  except Exception:raise gl.vm.UserError(f'{ERR} Transfer not found')
 @gl.public.view
 def get_transfer(self,i:str)->dict:
  x=self._get(i);return {'id':x.id,'origin':x.origin,'destination':x.destination,'recordTitle':x.title,'manifestUrl':x.manifest_url,'requirements':load(x.requirements),'attestationUrl':x.attestation_url,'status':x.status,'owner':x.owner,'seq':int(x.seq)}
 @gl.public.view
 def get_receipt(self,i:str)->dict:
  try:r=self.receipts[i]
  except Exception:raise gl.vm.UserError(f'{ERR} Receipt not found')
  return {'transferId':r.transfer_id,'status':r.status,'missing':load(r.missing),'mismatched':load(r.mismatched),'verified':load(r.verified),'rationale':r.rationale,'confidence':int(r.confidence),'originWallet':r.origin_wallet,'recipientWallet':r.recipient_wallet,'manifestSnapshot':r.manifest_snapshot,'attestationSnapshot':r.attestation_snapshot}
 @gl.public.view
 def get_transfers_page(self,offset:u256,limit:u256)->dict:
  s=int(offset);return {'items':[self.get_transfer(self.order[i]) for i in range(s,min(s+min(int(limit),30),int(self.count)))],'total':int(self.count)}
 @gl.public.write
 def plot_transfer(self,transfer_id:str,origin:str,destination:str,record_title:str,manifest_url:str,requirements:list[str])->None:
  transfer_id=clean(transfer_id,64);record_title=clean(record_title,220);manifest_url=clean(manifest_url,500);requirements=[clean(v,400) for v in requirements[:16] if len(clean(v,400))>=8]
  if not transfer_id or not origin or not destination or len(record_title)<10 or len(requirements)<2 or not manifest_url.startswith('https://'):raise gl.vm.UserError(f'{ERR} Complete public manifest required')
  try:self.transfers[transfer_id];raise gl.vm.UserError(f'{ERR} Transfer exists')
  except gl.vm.UserError:raise
  except Exception:pass
  self.transfers[transfer_id]=Transfer(transfer_id,clean(origin,100),clean(destination,100),record_title,manifest_url,dump(requirements),'','IN_TRANSIT',gl.message.sender_address.as_hex,self.count);self.order.append(transfer_id);self.count+=u256(1)
 @gl.public.write
 def acknowledge_handoff(self,transfer_id:str,recipient_attestation_url:str)->None:
  x=self._get(transfer_id);recipient=gl.message.sender_address.as_hex;url=clean(recipient_attestation_url,500)
  if x.status!='IN_TRANSIT' or x.owner==recipient:raise gl.vm.UserError(f'{ERR} Independent open recipient required')
  if not url.startswith('https://'):raise gl.vm.UserError(f'{ERR} Public attestation URL required')
  manifest_url=str(x.manifest_url);title=str(x.title);requirements=list(load(x.requirements))
  def evaluate():
   missing=[];mismatch=[];verified=[];manifest_ok=False;attestation_ok=False;ms='';ats=''
   try:
    ms=gl.nondet.web.get(manifest_url).body.decode('utf-8');m=json.loads(ms);offered=m.get('requirements',[]);manifest_ok=True
    if m.get('recordTitle')!=title:mismatch.append('MANIFEST_TITLE')
   except Exception:offered=[];missing.append('MANIFEST_UNAVAILABLE')
   try:
    ats=gl.nondet.web.get(url).body.decode('utf-8');a=json.loads(ats);accepted=a.get('acceptedRequirements',[]);attestation_ok=True
    if a.get('recordTitle')!=title:mismatch.append('ATTESTATION_TITLE')
   except Exception:accepted=[];missing.append('ATTESTATION_UNAVAILABLE')
   for req in requirements:
    if req not in offered:missing.append(req+'|MANIFEST_MISSING')
    elif req not in accepted:missing.append(req+'|RECIPIENT_MISSING')
    else:verified.append(req)
   for req in accepted:
    if req not in offered:mismatch.append(req+'|UNDECLARED_ACCEPTANCE')
   return json.dumps({'manifest_ok':manifest_ok,'attestation_ok':attestation_ok,'missing':sorted(set(missing)),'mismatched':sorted(set(mismatch)),'verified':sorted(set(verified)),'manifest':ms[:2400],'attestation':ats[:2400]},separators=(',',':'),sort_keys=True)
  r=json.loads(gl.eq_principle.strict_eq(evaluate));final=custody_gate(r['missing'],r['mismatched'],r['manifest_ok'],r['attestation_ok'])
  x.attestation_url=url;x.status=final;self.transfers[transfer_id]=x
  self.receipts[transfer_id]=Receipt(transfer_id,final,dump(r['missing']),dump(r['mismatched']),dump(r['verified']),'Exact frozen requirements were compared across the origin manifest and independent recipient attestation.',u256(100 if final=='RECEIVED' else 70),x.owner,recipient,r['manifest'],r['attestation'])
