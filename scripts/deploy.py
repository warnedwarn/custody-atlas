import json,os,re
from genlayer_py import create_client,create_account
from genlayer_py.chains import studionet
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));WS=os.path.abspath(os.path.join(ROOT,'..','..','..','..'))
def value(n):
 s=open(os.path.join(WS,'accounts.env'),encoding='utf-8').read();return re.search(rf'^\s*{n}\s*=\s*"?([^"\r\n]+)',s,re.M).group(1).strip()
def find(x):
 if isinstance(x,dict):
  if x.get('contract_address'):return x['contract_address']
  if x.get('contractAddress'):return x['contractAddress']
  if x.get('recipient') and str(x.get('tx_execution_result',''))=='1':return x['recipient']
  for v in x.values():
   r=find(v)
   if r:return r
 if isinstance(x,list):
  for v in x:
   r=find(v)
   if r:return r
def main():
 assert value('ACCOUNT_2_GITHUB_USERNAME')=='warnedwarn';a=create_account(account_private_key=value('ACCOUNT_2_GENLAYER_PRIVATE_KEY'));c=create_client(chain=studionet,account=a);h=c.deploy_contract(code=open(os.path.join(ROOT,'contracts','contract.py'),encoding='utf-8').read(),args=[]);print('deployTx',h,flush=True);addr=find(c.wait_for_transaction_receipt(transaction_hash=h,status='ACCEPTED',retries=80,interval=20000));assert addr;out={'coordinate':{'contract':addr,'plot_tx':h},'map':'StudioNet','surveyor':a.address,'route_rule':'exact-counterparty-match'};open(os.path.join(ROOT,'atlas-coordinate.json'),'w').write(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
if __name__=='__main__':main()
