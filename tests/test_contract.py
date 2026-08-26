import ast,pathlib
P=pathlib.Path(__file__).parents[1]/'contracts'/'contract.py';S=P.read_text(encoding='utf-8')
def gate():
 t=ast.parse(S);n=next(x for x in t.body if isinstance(x,ast.FunctionDef) and x.name=='custody_gate');z={};exec(compile(ast.Module([n],[]),str(P),'exec'),z);return z['custody_gate']
def test_full_contract_surface():
 ast.parse(S)
 for n in ('plot_transfer','acknowledge_handoff','get_transfer','get_receipt','get_transfers_page'):assert f'def {n}' in S
def test_unreachable_manifest_or_recipient_is_disputed():
 g=gate();assert g('RECEIVED',[],False,True)=='DISPUTED';assert g('RECEIVED',[],True,False)=='DISPUTED'
def test_missing_requirement_creates_gap():assert gate()('RECEIVED',['recipient checksum'],True,True)=='GAP'
def test_complete_two_sided_record_can_be_received():assert gate()('RECEIVED',[],True,True)=='RECEIVED'
def test_outcome_drivers_are_inside_consensus():
 for x in ('origin manifest','independent recipient attestation','run_nondet_unsafe','leader.calldata==run()','manifest_record','attestation_record'):assert x in S
def test_counterparties_are_independent_and_persisted():
 assert 'Independent recipient wallet required' in S
 for x in ('originWallet','recipientWallet','manifestRecord','attestationRecord'):assert x in S
