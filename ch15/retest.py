"""Examiner runs with a fresh integer seed and withholds the key until the attempt."""
import random,sys
from decimal import Decimal as D
def generate(seed):
    rng=random.Random(seed)
    face=rng.choice([40,60,80,120,140,160])
    tax=rng.choice([10,15,20,25])
    previous=rng.choice([98,99,100])
    current=previous-rng.choice([1,2])
    stress=current-rng.choice([2,3,4])
    inclusive=rng.choice([True,False])
    k=D(face)*(100-tax)/10000
    limit=k*(current-stress)
    packet=dict(face_USDm=face,cost=100,prices=[previous,current,stress],benefit_percent=tax,allowance_USDm=str(limit),inclusive=inclusive)
    key=dict(opening=(previous-100)*k,closing=(current-100)*k,period=(current-previous)*k,
        now_loss=limit,now_call=inclusive,now_room=0,now_use=100,
        earlier_loss=(previous-stress)*k,earlier_call=True,earlier_room=(current-previous)*k,
        earlier_use=100*(previous-stress)*k/limit,mirror_gross=D(face)*(previous-stress)/100)
    return packet,key
if __name__=='__main__':
    packet,key=generate(int(sys.argv[1]))
    print('Replace Station numbers and operator. Use original dates, roles and certificate.',packet)
    if '--key' in sys.argv:print(key)
