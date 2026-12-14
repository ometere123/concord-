"""Frozen truth table. Enumerate complete open-loop orders and recovery maps."""
from itertools import product
import json

def oracle(bits):
    fresh0,fresh1,key0,key1,durable0,durable1,observe,reverse,allowC,allowS,long = bits
    def accepted(c,s):
        # Two worlds. Enumerate decisions even when they must coincide.
        duplicate = not [durable0,durable1][s] or ([fresh0,fresh1][c] and [key0,key1][s])
        return any(a and not (b and duplicate) and (observe or a==b)
                   for a,b in product(range(2),repeat=2))
    start,end = int(reverse),int(not reverse)
    endpoints = accepted(start,start) and accepted(end,end)
    return dict(endpoints=endpoints, robust=bool(long and endpoints and
        ((allowC and accepted(end,start)) or (allowS and accepted(start,end)))),
        retryFails=bool(not [durable0,durable1][end] or
                        ([fresh0,fresh1][start] and [key0,key1][end])))

if __name__=='__main__':
    for bits in product([False,True],repeat=11):
        print(json.dumps([bits,oracle(bits)]))
