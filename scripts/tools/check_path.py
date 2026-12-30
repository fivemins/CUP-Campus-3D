# Clearance of the one-take camera path (film_onetake.py). Two steps, because ray casts in the full scene take 20 ms each:
# blender -b cup_campus_sample.blend -P scripts/tools/check_path.py -- <cloud.npz>      once per rebuild, about 4 minutes
# python scripts/tools/check_path.py <cloud.npz>                                        seconds, after every change of the path (needs scipy)
# NEAR = the camera comes too close to something; SIGHT = something stands within 14 m in the middle of the picture.
import sys, os, json
import numpy as np
if '--' in sys.argv:
    out = sys.argv[sys.argv.index('--') + 1]
    import bpy, time
    t0=time.time(); g=np.random.default_rng(1)
    print('CLOUD start',flush=True); dg=bpy.context.evaluated_depsgraph_get(); B=np.array([-340,800,-790,260.])
    def thin(P,h):
        k=np.floor(P/h).astype(np.int64); k=(k[:,0]+4000)*8000*2000+(k[:,1]+4000)*2000+k[:,2]+100; return P[np.unique(k,return_index=True)[1]]
    k_=0; cache={}; A=[]; ID=[]; names=[]; cams={}
    def local(me,big):
        v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); return v.reshape(-1,3)
    def tri(me):
        me.calc_loop_triangles(); f=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',f); return f.reshape(-1,3)
    for o in bpy.data.objects:
        if o.type=='CAMERA' and o.name.startswith('Campus_'): d=-o.matrix_world.col[2].xyz; cams[o.name]=[round(v,2) for v in (*o.matrix_world.translation,*d,o.data.lens)]
    for i in dg.object_instances:
        o=i.object; k_+=1
        if k_%4000==0: print('CLOUD at',k_,len(A),'%.0fs'%(time.time()-t0),flush=True)
        if o.type!='MESH': continue
        M=np.array(i.matrix_world); bb=np.array([M@np.r_[c[:],1] for c in o.bound_box])[:,:3]; lo,hi=bb.min(0),bb.max(0)
        if hi[2]<.6 or hi[0]<B[0] or lo[0]>B[1] or hi[1]<B[2] or lo[1]>B[3] or 'Grass' in o.name: continue
        n=o.data.name; users=o.data.users
        if users>3 or i.is_instance:      # vegetation, props
            if hi[2]-lo[2]<1.: continue
            if n not in cache: cache[n]=local(o.data,0)
            s=float(np.linalg.norm(M[:3,0])); key=(n,'t')
            if key not in cache: cache[key]=thin(cache[n],.45/max(s,.05))
            P=cache[key]@M[:3,:3].T+M[:3,3]; kind=1
        else:
            v=local(o.data,1)@M[:3,:3].T+M[:3,3]; f=tri(o.data); a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
            if hi[0]-lo[0]>1500: continue
            m=np.minimum(np.floor(ar/.3+g.random(len(ar))),60000).astype(int)*(ar>.05)
            if m.sum()>4e5: m=(m*(4e5/m.sum())).astype(int)
            if len(v)>60000: v=v[g.choice(len(v),60000,False)]; a,b,c=a,b,c
            r=np.repeat(np.arange(len(f)),m); u=g.random((len(r),2)).astype(np.float32); q=u.sum(1)>1; u[q]=1-u[q]; P=np.vstack([v,a[r]+(b-a)[r]*u[:,:1]+(c-a)[r]*u[:,1:]]); kind=0
        P=P[(P[:,2]>.4)&(P[:,0]>B[0])&(P[:,0]<B[1])&(P[:,1]>B[2])&(P[:,1]<B[3])]
        if not len(P): continue
        P=thin(P.astype(np.float32),.45); A.append(P); names.append(o.name); ID.append(np.full(len(P),(len(names)-1)*2+kind,np.int32))
    P=np.vstack(A); I=np.concatenate(ID); np.savez(out,P=P,I=I); json.dump(dict(names=names,cams=cams),open(out+'.json','w',encoding='utf-8'),ensure_ascii=False)
    print('CLOUD',len(P),'pts',len(names),'objs %.0fs'%(time.time()-t0))

else:
    out = sys.argv[1]
    from scipy.spatial import cKDTree
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import film_onetake
    P, D = film_onetake.path()[:2]; c=np.load(out); Q,I=c['P'],c['I']; J=json.load(open(out+'.json',encoding='utf-8')); N=J['names']
    r,i=cKDTree(Q).query(P,distance_upper_bound=30); fps=30; v=np.linalg.norm(np.diff(P,axis=0),axis=1)*30; v=np.r_[v,v[-1]]
    bad=(r<np.where(P[:,2]<6,1.2,2.5)); k=0
    while k<len(P):
        if bad[k]:
            e=k
            while e+1<len(P) and bad[min(e+1,len(P)-1)] : e+=1
            m=k+int(np.argmin(r[k:e+1])); print('NEAR %.1f-%.1f s  min %.2f m at %s z=%.1f  %s'%(k/30,e/30,r[m],P[m,:2].round(1),P[m,2],N[I[i[m]]//2]),'obj at',Q[i[m]].round(1)); k=e+1
        k+=1
    # what stands in the line of sight within 12 m
    T=cKDTree(Q); t=np.arange(1.5,14,.5); lines=[]
    for f in range(0,len(P),15):
        q=P[f]+D[f]*t[:,None]; rr,ii=T.query(q,distance_upper_bound=.8); h=np.where(rr<.8)[0]
        if len(h): lines.append((f/30,t[h[0]],N[I[ii[h[0]]]//2]))
    print('SIGHT blocked:',[(round(a,1),b,n) for a,b,n in lines])
