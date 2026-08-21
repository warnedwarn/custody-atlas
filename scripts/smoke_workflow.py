import json,os,re,time
from genlayer_py import create_client,create_account
from genlayer_py.chains import testnet_bradbury
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));WS=os.path.abspath(os.path.join(ROOT,'..','..','..','..'))
def value(n):
 s=open(os.path.join(WS,'accounts.env'),encoding='utf-8').read();return re.search(rf'^\s*{n}\s*=\s*"?([^"\r\n]+)',s,re.M).group(1).strip()
def submit(fn):
 last=None
 for pause in (0,3,7,12):
  if pause:time.sleep(pause)
  try:return fn()
  except Exception as exc:last=exc
 raise last
def main():
 a=create_account(account_private_key=value('ACCOUNT_2_GENLAYER_PRIVATE_KEY'));c=create_client(chain=testnet_bradbury,account=a);address=json.load(open(os.path.join(ROOT,'atlas-coordinate.json')))['coordinate']['contract'];i='CA-'+str(int(time.time()));h=submit(lambda:c.write_contract(address=address,function_name='plot_transfer',args=[i,'Rotterdam City Archive','Delfshaven Reading Room','Harbour Works Photographic Register','https://www.rotterdam.nl/',['Checksum published','Receiving desk acknowledgement']]));print('plotTx',h,flush=True);c.wait_for_transaction_receipt(transaction_hash=h,status='ACCEPTED',retries=80,interval=20000);g=submit(lambda:c.write_contract(address=address,function_name='acknowledge_handoff',args=[i,['Checksum matched','Receiving desk signed']]));print('ackTx',g,flush=True);c.wait_for_transaction_receipt(transaction_hash=g,status='ACCEPTED',retries=80,interval=20000);results={'plot':c.get_transaction(transaction_hash=h).get('tx_execution_result_name'),'ack':c.get_transaction(transaction_hash=g).get('tx_execution_result_name')};print(json.dumps(results));assert all(v=='FINISHED_WITH_RETURN' for v in results.values())
if __name__=='__main__':main()
