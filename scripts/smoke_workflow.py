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
def wait_final(client,tx):
 for _ in range(90):
  status=client.provider.make_request('gen_getTransactionStatus',[{'txId':tx}])['result']['status']
  if status in ('Accepted','Finalized'):return status
  if status in ('Undetermined','Canceled','ValidatorsTimeout','LeaderTimeout'):raise RuntimeError(f'{tx} ended as {status}')
  time.sleep(10)
 raise TimeoutError(tx)
def main():
 origin=create_account(account_private_key=value('ACCOUNT_2_GENLAYER_PRIVATE_KEY'));recipient=create_account(account_private_key=value('ACCOUNT_3_GENLAYER_PRIVATE_KEY'));c=create_client(chain=testnet_bradbury,account=origin);rc=create_client(chain=testnet_bradbury,account=recipient);address=json.load(open(os.path.join(ROOT,'atlas-coordinate.json')))['coordinate']['contract'];i='CA-'+str(int(time.time()));h=submit(lambda:c.write_contract(address=address,function_name='plot_transfer',args=[i,'Rotterdam City Archive','Delfshaven Reading Room','Harbour Works Photographic Register','https://www.rotterdam.nl/',['Checksum published','Receiving desk acknowledgement']]));print('plotTx',h,flush=True);wait_final(c,h);g=submit(lambda:rc.write_contract(address=address,function_name='acknowledge_handoff',args=[i,'https://www.rotterdam.nl/']));print('ackTx',g,flush=True);wait_final(rc,g);plot_name=c.get_transaction(transaction_hash=h).get('tx_execution_result_name');ack_name=rc.get_transaction(transaction_hash=g).get('tx_execution_result_name');print(json.dumps({'plot':plot_name,'ack':ack_name}),flush=True);assert plot_name=='FINISHED_WITH_RETURN' and ack_name=='FINISHED_WITH_RETURN';receipt=rc.read_contract(address=address,function_name='get_receipt',args=[i]);results={'plot':plot_name,'ack':ack_name,'independent':receipt['originWallet']!=receipt['recipientWallet'],'snapshots':bool(receipt['manifestRecord']) and bool(receipt['attestationRecord'])};print(json.dumps(results));assert results['independent'] and results['snapshots']
if __name__=='__main__':main()
