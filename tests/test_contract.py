import ast,pathlib
P=pathlib.Path(__file__).parents[1]/'contracts'/'contract.py';S=P.read_text()
def gate():
 n=next(x for x in ast.parse(S).body if isinstance(x,ast.FunctionDef) and x.name=='counterseal_gate');z={};exec(compile(ast.Module([n],[]),str(P),'exec'),z);return z['counterseal_gate']
def test_surface():
 ast.parse(S)
 for x in ('open_pact','sign_receipt','sign_inspection','convene_counterseal','get_verdict'):assert f'def {x}' in S
def test_gate_fail_closed():
 g=gate();assert g(False,False,True,True,[])=='AWAITING_SIGNATURES';assert g(True,True,False,True,[])=='BLOCKED';assert g(True,True,True,False,[])=='BLOCKED';assert g(True,True,True,True,['x'])=='BLOCKED';assert g(True,True,True,True,[])=='COUNTERSEALED'
def test_bound_roles_and_consensus():
 for x in ('Only the named recipient','Only the named inspector','must be independent','RECIPIENT_HASH_MISMATCH','INSPECTOR_HASH_MISMATCH','strict_eq(evaluate)'):assert x in S
