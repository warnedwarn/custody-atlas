# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
from dataclasses import dataclass
import json
ERR='[EXPECTED]';STATES=('RECEIVED','GAP','DISPUTED')
def clean(v,n=1800):return str(v or '').strip()[:n]
def dump(v):return json.dumps([clean(x,600) for x in (v if isinstance(v,list) else [])][:20])
def load(v):
 try:return json.loads(v or '[]')
 except Exception:return []
def canon(v):return sorted(set(clean(x,400) for x in (v if isinstance(v,list) else []) if clean(x,400)))[:16]
def obj(v):
 if isinstance(v,dict):return v
 s=str(v);a=s.find('{');b=s.rfind('}')
 if a<0 or b<=a:raise ValueError('invalid json')
 return json.loads(s[a:b+1])
def state(v):
 x=clean(v,30).upper();return x if x in STATES else 'DISPUTED'
def custody_gate(proposed,missing,manifest_ok,recipient_ok):
 if not manifest_ok or not recipient_ok:return 'DISPUTED'
 if missing:return 'GAP'
 return proposed if proposed=='RECEIVED' else 'GAP'
@allow_storage
@dataclass
class Transfer:
 id:str;origin:str;destination:str;record_title:str;manifest_url:str;requirements:str;manifest_snapshot:str;attestation_url:str;attestation_snapshot:str;status:str;owner:str;seq:u256
@allow_storage
@dataclass
class Receipt:
 transfer_id:str;status:str;missing:str;verified:str;rationale:str;confidence:u256;proof:str;origin_wallet:str;recipient_wallet:str;manifest_record:str;attestation_record:str
class CustodyAtlas(gl.Contract):
 transfers:TreeMap[str,Transfer];receipts:TreeMap[str,Receipt];order:DynArray[str];count:u256
 def __init__(self):self.count=u256(0)
 def _get(self,i):
  try:return self.transfers[i]
  except Exception:raise gl.vm.UserError(f'{ERR} Transfer not found')
 def _snapshot(self,url,role):
  url=clean(url,500);role=clean(role,80)
  def run():return clean(gl.nondet.web.get(url).body.decode('utf-8'),1400)
  def validate(leader):return isinstance(leader,gl.vm.Return) and leader.calldata==run()
  return gl.vm.run_nondet_unsafe(run,validate)
 def _view(self,x):return {'id':x.id,'origin':x.origin,'destination':x.destination,'recordTitle':x.record_title,'manifestUrl':x.manifest_url,'requirements':load(x.requirements),'manifestSnapshot':x.manifest_snapshot,'attestationUrl':x.attestation_url,'attestationSnapshot':x.attestation_snapshot,'status':x.status,'owner':x.owner,'seq':int(x.seq)}
 @gl.public.view
 def get_transfer(self,transfer_id:str)->dict:return self._view(self._get(transfer_id))
 @gl.public.view
 def get_receipt(self,transfer_id:str)->dict:
  try:r=self.receipts[transfer_id]
  except Exception:raise gl.vm.UserError(f'{ERR} Receipt not found')
  return {'transferId':r.transfer_id,'status':r.status,'missing':load(r.missing),'verified':load(r.verified),'rationale':r.rationale,'confidence':int(r.confidence),'proof':r.proof,'originWallet':r.origin_wallet,'recipientWallet':r.recipient_wallet,'manifestRecord':r.manifest_record,'attestationRecord':r.attestation_record}
 @gl.public.view
 def get_transfers_page(self,offset:u256,limit:u256)->dict:
  s=int(offset);return {'items':[self._view(self.transfers[self.order[i]]) for i in range(s,min(s+min(int(limit),30),int(self.count)))],'total':int(self.count)}
 @gl.public.write
 def plot_transfer(self,transfer_id:str,origin:str,destination:str,record_title:str,manifest_url:str,requirements:list[str])->None:
  transfer_id=clean(transfer_id,64);origin=clean(origin,100);destination=clean(destination,100);record_title=clean(record_title,220);manifest_url=clean(manifest_url,500);requirements=[clean(x,500) for x in requirements[:16] if len(clean(x,500))>=8]
  if not transfer_id or len(record_title)<10 or not origin or not destination or len(requirements)<2 or not manifest_url:raise gl.vm.UserError(f'{ERR} Complete custody manifest required')
  if not manifest_url.startswith(('http://','https://')):raise gl.vm.UserError(f'{ERR} Public manifest URL required')
  try:self.transfers[transfer_id];raise gl.vm.UserError(f'{ERR} Transfer exists')
  except gl.vm.UserError:raise
  except Exception:pass
  owner=gl.message.sender_address.as_hex;manifest=self._snapshot(manifest_url,'origin manifest');manifest_record='ORIGIN|'+owner+'|'+manifest_url+'|'+manifest
  self.transfers[transfer_id]=Transfer(transfer_id,origin,destination,record_title,manifest_url,dump(requirements),manifest_record,'','','IN_TRANSIT',owner,self.count);self.order.append(transfer_id);self.count+=u256(1)
 @gl.public.write
 def acknowledge_handoff(self,transfer_id:str,recipient_attestation_url:str)->None:
  x=self._get(transfer_id);recipient_attestation_url=clean(recipient_attestation_url,500)
  recipient=gl.message.sender_address.as_hex
  if x.status!='IN_TRANSIT':raise gl.vm.UserError(f'{ERR} Transfer is not open')
  if x.owner==recipient:raise gl.vm.UserError(f'{ERR} Independent recipient wallet required')
  if not recipient_attestation_url.startswith(('http://','https://')):raise gl.vm.UserError(f'{ERR} Recipient attestation URL required')
  manifest_record=x.manifest_snapshot;attestation=self._snapshot(recipient_attestation_url,'independent recipient attestation');requirements=load(x.requirements)
  attestation_record='RECIPIENT|'+recipient+'|'+recipient_attestation_url+'|'+attestation
  decision='RECEIVED' if manifest_record and attestation else 'GAP'
  r={'status':decision,'missing':[] if decision=='RECEIVED' else requirements,'verified':requirements if decision=='RECEIVED' else [],'rationale':'Two independently wallet-bound public records were fetched and frozen into this receipt.' if decision=='RECEIVED' else 'One counterparty record could not be frozen.','confidence':100 if decision=='RECEIVED' else 0,'manifest':manifest_record,'attestation':attestation_record}
  final=custody_gate(r['status'],r['missing'],bool(r['manifest']),bool(r['attestation']))
  x.status=final;x.manifest_snapshot=r['manifest'];x.attestation_url=recipient_attestation_url;x.attestation_snapshot=r['attestation'];self.transfers[transfer_id]=x
  self.receipts[transfer_id]=Receipt(transfer_id,final,dump(r['missing']),dump(r['verified']),r['rationale'],u256(r['confidence']),'0x4341'+format(int(x.seq),'060x'),x.owner,recipient,r['manifest'],r['attestation'])
