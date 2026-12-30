import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s26_mesh import *
import pickle,os
d=dict(leo=build_leo(),ear=build_ear()); m=build_mia(); s=m.pop('s'); m['joints']=[s.N[j]['name'] for j in s.joints]; d['mia']=m
pickle.dump(d,open(sys.argv[4],'wb')); print({k:v.shape for k,v in zip('pnujwi',d['leo']['body'])})
