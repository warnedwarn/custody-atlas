import ast,pathlib
P=pathlib.Path(__file__).parents[1]/'contracts'/'contract.py';S=P.read_text()
def gate():
 n=next(x for x in ast.parse(S).body if isinstance(x,ast.FunctionDef) and x.name=='custody_gate');z={};exec(compile(ast.Module([n],[]),str(P),'exec'),z);return z['custody_gate']
def test_surface():
 ast.parse(S)
 for x in ('plot_transfer','acknowledge_handoff','get_transfer','get_receipt'):assert f'def {x}' in S
def test_gate():
 g=gate();assert g([],[],True,True)=='RECEIVED';assert g(['x'],[],True,True)=='GAP';assert g([],['x'],True,True)=='DISPUTED';assert g([],[],False,True)=='DISPUTED'
def test_exact_comparison_is_consensus_driven():
 for x in ('strict_eq(evaluate)','MANIFEST_MISSING','RECIPIENT_MISSING','UNDECLARED_ACCEPTANCE','acceptedRequirements','recordTitle'):assert x in S
 assert "decision='RECEIVED' if" not in S
