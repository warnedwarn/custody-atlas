import json,os,re,time
from genlayer_py import create_client,create_account
from genlayer_py.chains import studionet
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));WS=os.path.abspath(os.path.join(ROOT,'..','..','..','..'))
def value(n):return re.search(rf'^\s*{n}\s*=\s*"?([^"\r\n]+)',open(os.path.join(WS,'accounts.env')).read(),re.M).group(1).strip()
def wait(c,h):
 for _ in range(100):
  r=c.provider.make_request('gen_getTransactionStatus',[h])['result'];s=str(r.get('status') if isinstance(r,dict) else r).upper()
  if s in ('ACCEPTED','FINALIZED'):return
  if s in ('UNDETERMINED','CANCELED','VALIDATORSTIMEOUT','LEADERTIMEOUT'):raise RuntimeError(s)
  time.sleep(6)
 raise TimeoutError(h)
def send(c,a,n,args):h=c.write_contract(address=a,function_name=n,args=args);print(n,h,flush=True);wait(c,h);return h
def main():
 ac=[create_account(account_private_key=value(f'ACCOUNT_{i}_GENLAYER_PRIVATE_KEY')) for i in (2,3,4)];cs=[create_client(chain=studionet,account=x) for x in ac];a=json.load(open(os.path.join(ROOT,'atlas-coordinate.json')))['coordinate']['contract'];i='PACT-'+str(int(time.time()));finger='sha256:9b8b7a2f6d91a550f76d6f7b10678d6ae8b9d98f32c680d7a4cb72b5ea44c329'
 tx=[send(cs[0],a,'open_pact',[i,ac[1].address,ac[2].address,'Cold-chain vaccine case 7A',['Temperature remained between 2C and 8C','Tamper seal remained intact'],finger]),send(cs[1],a,'sign_receipt',[i,True,finger,[]]),send(cs[2],a,'sign_inspection',[i,True,finger,[]]),send(cs[0],a,'convene_counterseal',[i])];v=cs[0].read_contract(address=a,function_name='get_verdict',args=[i]);assert v['gate']=='COUNTERSEALED' and len(set([v['issuer'],v['recipient'],v['inspector']]))==3;print(json.dumps({'pact':i,'gate':v['gate'],'transactions':tx}))
if __name__=='__main__':main()
