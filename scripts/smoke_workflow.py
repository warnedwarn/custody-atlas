import json,os,re,time
from genlayer_py import create_client,create_account
from genlayer_py.chains import studionet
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
  result=client.provider.make_request('gen_getTransactionStatus',[tx])['result'];status=result.get('status') if isinstance(result,dict) else result
  status=str(status).upper()
  if status in ('ACCEPTED','FINALIZED'):return status
  if status in ('UNDETERMINED','CANCELED','VALIDATORSTIMEOUT','LEADERTIMEOUT'):raise RuntimeError(f'{tx} ended as {status}')
  time.sleep(10)
 raise TimeoutError(tx)
def main():
 origin=create_account(account_private_key=value('ACCOUNT_2_GENLAYER_PRIVATE_KEY'));recipient=create_account(account_private_key=value('ACCOUNT_3_GENLAYER_PRIVATE_KEY'));c=create_client(chain=studionet,account=origin);rc=create_client(chain=studionet,account=recipient);address=json.load(open(os.path.join(ROOT,'atlas-coordinate.json')))['coordinate']['contract'];i='CA-'+str(int(time.time()));base='https://raw.githubusercontent.com/warnedwarn/custody-atlas/main/frontend/public/';requirements=['catalogue-checksum=sha256:7baf2d9c','public-access=reading-room','box-count=24'];h=submit(lambda:c.write_contract(address=address,function_name='plot_transfer',args=[i,'Rotterdam City Archive','Delfshaven Reading Room','Harbour Works Photographic Register',base+'origin-manifest.json',requirements]));print('plotTx',h,flush=True);wait_final(c,h);g=submit(lambda:rc.write_contract(address=address,function_name='acknowledge_handoff',args=[i,base+'recipient-attestation.json']));print('ackTx',g,flush=True);wait_final(rc,g);receipt=rc.read_contract(address=address,function_name='get_receipt',args=[i]);results={'plotTx':h,'ackTx':g,'status':receipt['status'],'verified':receipt['verified'],'missing':receipt['missing'],'mismatched':receipt['mismatched'],'independent':receipt['originWallet']!=receipt['recipientWallet'],'snapshots':bool(receipt['manifestSnapshot']) and bool(receipt['attestationSnapshot'])};print(json.dumps(results));assert results['status']=='RECEIVED' and results['verified']==sorted(requirements) and not results['missing'] and not results['mismatched'] and results['independent'] and results['snapshots']
if __name__=='__main__':main()
