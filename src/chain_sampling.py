"""Seeded review sampling with explicit hard diversity caps."""
from collections import Counter
import random


def sample(chains, seed=42, target=80, per_pattern=3, per_start=8, per_hop=25, admin_cap=30):
    rng=random.Random(seed); pool=sorted(chains,key=lambda x:x.chain_id); rng.shuffle(pool)
    pattern=Counter(); start=Counter(); hops=Counter(); admin=0; out=[]
    # Round-robin hops, using randomized order inside each hop.
    buckets={h:[c for c in pool if c.num_hops==h] for h in (1,2,3,4)}
    while len(out)<target and any(buckets.values()):
        for hop in (1,2,3,4):
            while buckets[hop] and len(out)<target:
                c=buckets[hop].pop(); key=tuple(c.relation_path)
                is_admin=all(p in {'P17','P131','P150','P36'} for p in key)
                if pattern[key]>=per_pattern or start[c.start_entity_id]>=per_start or hops[hop]>=per_hop or (is_admin and admin>=admin_cap): continue
                out.append(c); pattern[key]+=1;start[c.start_entity_id]+=1;hops[hop]+=1;admin+=is_admin;break
    return out
