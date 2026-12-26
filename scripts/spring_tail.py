"""Remove only provably unused terminal spring simulation joints, retaining
one actual tail node and all scene nodes/weights. Caller determines weighted
nodes across every active skin, and supplies referenced/constraint nodes.
"""
def trim_unweighted_suffix(joints, used_nodes, protected_nodes=()):
    import copy
    used=set(used_nodes)|set(protected_nodes)
    if len(joints)<2:return copy.deepcopy(joints)
    active=[i for i,j in enumerate(joints) if j['node'] in used]
    if not active:return copy.deepcopy(joints) # unknown purpose; fail closed
    last=max(active)
    # Preserve first unweighted tail to define the last simulated direction.
    return copy.deepcopy(joints[:last+2])
