"""Independent held-out case. Each version move straddles a pending request.
The old receiver may have persisted an effect. A server replacement cannot
recognize the old key unless the namespaces match and records transfer.
Client replacement inherits the request, then uses its own retry rule.
"""
import json
from itertools import product

for old,new,old_key,new_key,transfer,observed,reverse in product([False,True],repeat=7):
    fresh=[old,new]
    key=[old_key,new_key]
    a=int(reverse)
    b=1-a
    steady=lambda i:not (fresh[i] and key[i])
    endpoints=steady(a) and steady(b)
    shared=transfer and old_key==new_key
    # Independently calculate whether blind retry can ever duplicate on each path.
    # Matching key schemes and safe endpoints imply safe inherited keys.
    client_first=endpoints and shared
    server_first=endpoints and shared
    print(json.dumps([[old,new,old_key,new_key,transfer,observed,reverse],
                      bool(observed or client_first or server_first)]))
