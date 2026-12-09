"""Cập nhật tăng dần: giữ nguyên số liệu đã xử lý (build/base_D.json, đến 30/11), thêm phần mới:
 1. Đơn online (mã sale số) từ payment JSON sau ngày chốt của base; ưu tiên dòng capdon nếu có (đủ sản phẩm).
 2. Kênh ABBank (mã sale 'E…') từ payment JSON, nhóm 'Đối tác – ABBank'; sản phẩm 'Chưa xác định'.
 3. Đơn chờ cấp: thay bằng chocap_raw (da_thanh_toan=1).
Chạy: python src/update_delta.py <thu_muc_Data_json> <thu_muc_raw> <nhanvien_phancap.xlsx>   -> build/data.js"""
import json,sys,glob,re,os,collections as C,datetime as dt
import pandas as pd
sys.path.insert(0,os.path.dirname(__file__))
from hr_map import HR,k9,canon
DATA,RAW,HRX_P=sys.argv[1],sys.argv[2],sys.argv[3]
B=json.load(open('build/base_D.json'));dic=B['dic'];R=B['R'];A=B['A'];AN=B['an'];QT=B['qt'];CHG=B['chg']
BASE_CUT=B['asof']                                   # ngày chốt của số liệu gốc
HRX=HR(HRX_P)
g=lambda p:glob.glob(os.path.join(DATA,p))[0]
num=lambda s:float(str(s).replace(',','')) if s not in(None,'') else 0.0
pdate=lambda s:dt.datetime.strptime(s,'%B %d, %Y, %I:%M %p')
mi=lambda d:d.year*12+d.month-1
def e(k,v):
    if v in dic[k]:return dic[k].index(v)
    dic[k].append(v)
    if k in QT:QT[k].append({'q3':3,'q2':2,'q1':1}.get(k,0))
    return len(dic[k])-1
def ch_i(name,grp=None):
    i=e('ch',name)
    if grp:CHG[str(i)]=grp
    return i
UNK_SP=e('sp','(Chưa xác định)');UNK_NBH=e('nbh','(Chưa xác định)');LB_OTHER=e('lb','Khác')
# ---- tra đại lý theo tên (chỉ khi tên duy nhất) ----
nm=C.defaultdict(list)
for i,n in enumerate(AN):nm[canon(n)].append(i)
byn={k:v[0] for k,v in nm.items() if len(v)==1}
ag_code={}                                            # mã sale -> chỉ số đại lý (cả đại lý mới thêm)
def agent_of(code,first_ym):
    k=k9(code) if re.fullmatch(r'\d+',str(code or '')) else str(code).strip().upper()
    if k in ag_code:return ag_code[k]
    ai=None
    if re.fullmatch(r'\d+',str(code or '')):
        r=HRX.rows.get(k)
        if r is not None:ai=byn.get(canon(r['Họ tên']))
    if ai is None:ai=-1
    ag_code[k]=ai;return ai
HRCH={'AFFINA_Fieldman':'Fieldman','Core Agency':'Core Agency','Neo':'Neo','CTV_TSA (TSA 2)':'CTV_TSA (TSA 2)','TSA':'TSA'}
def tiers_num(code):
    t=HRX.tiers(code)
    return t if t else None
def ids3(t):return e('q3',t[0]),e('q2',t[1]),e('q1',t[2])
# ---- 1) bỏ đơn chờ cấp cũ; thay bằng chocap_raw ----
R[:]=[r for r in R if r[10]!=1]
LBMAP=lambda sp,nv:'BHYT/BHXH' if re.search(r'BHYT|BHXH',sp,re.I) else 'Xe máy' if re.search(r'XE (MOTO|ĐIỆN)',sp,re.I) else 'Ô tô' if re.search(r'Ô TÔ|OTO',sp,re.I) else {'Sức Khỏe':'Sức khỏe','Tài Sản':'Tài sản','Xe ô tô':'Ô tô'}.get(nv,'Khác')
SPMAP=lambda sp,prog:('Affina Care' if re.search(r'AFFINA CARE',prog,re.I) else 'Affina 100' if re.search(r'AFFINA 100',prog,re.I) else 'MIC Care' if re.search(r'MIC CARE',prog,re.I) else 'TNDS ô tô' if re.search(r'TNDS BẮT BUỘC',prog,re.I) else 'BHYT hộ gia đình' if re.search(r'BHYTHGD',sp) else 'BHXH tự nguyện' if re.search(r'BHXH',sp) else 'Affina_Sống_Khỏe' if re.search(r'Sống Khỏe',prog,re.I) else sp.strip())
NBHMAP={'TCGIns':'TCGI','PVI DIGITAL':'PVI','TASCO':'Tasco','BMIBN':'Bảo Minh'}
ck=pd.read_excel(os.path.join(RAW,'chocap_raw.xlsx'),dtype=str);ck=ck[ck.da_thanh_toan=='1']
nck=0
for _,x in ck.iterrows():
    d=dt.datetime.strptime(x.Ngay_tao[:19],'%Y-%m-%d %H:%M:%S');code=x.Ma_sale
    t=tiers_num(code)
    ai=agent_of(code,mi(d));ch=A[ai][0] if ai>=0 else e('ch','H.O — chưa phân loại')
    if t is None:q=(A[ai][3],A[ai][4],A[ai][5]) if ai>=0 else (e('q3','(Chưa gán)'),e('q2','(Chưa gán)'),e('q1','(Chưa gán)'))
    else:q=ids3(t)
    sp=SPMAP(x.ten_san_pham,str(x.Ten_Chuong_trinh));spi=dic['sp'].index(sp) if sp in dic['sp'] else e('sp',sp)
    lb=LBMAP(x.ten_san_pham,x.Nghiep_vu);lbi=e('lb',lb)
    nb=NBHMAP.get(x.ten_NBH,x.ten_NBH);nbi=dic['nbh'].index(nb) if nb in dic['nbh'] else UNK_NBH
    tt=1 if re.search(r'TÁI TỤC|TT$|RENEW',str(x.Ten_Chuong_trinh),re.I) else 0
    R.append([ch,lbi,spi,q[0],q[1],q[2],mi(d),d.day,round(float(x.Phi_don_co_VAT)),1,1,tt,ai,nbi,1]);nck+=1
# ---- 2) payment JSON ----
P=json.load(open(g('payment*')))
cd=pd.read_excel(os.path.join(RAW,'capdon.xlsx'),sheet_name='DS tổng',dtype=str)
cd=cd[cd['Ngày thanh toán']>BASE_CUT]
cd_ids=set(cd.DB_ma_hop_dong_affina.dropna())|set(cd.Ma_HD_Affina.dropna())
renew_ids={x['Ma HD tai tuc'] for x in json.load(open(g('renewal*'))) if x['Ma HD tai tuc']}|{x['Ma HD tai tuc'] for x in json.load(open(g('danh_sach*')))}
S={}
for s in json.load(open(g('sales*'))):S.setdefault((s['Ma nhan vien'] or '').strip().upper(),s)
nfix=C.Counter()
# 2a) dòng capdon sau ngày chốt (đủ sản phẩm / loại BH / nhà BH)
LBC={'BHSK':'Sức khỏe','Sức Khỏe':'Sức khỏe','BHXM':'Xe máy','BHYT/BHXH':'BHYT/BHXH','BHOTO':'Ô tô','SME':'Khác'}
for _,x in cd.iterrows():
    if x['Nguồn cấp đơn']=='Chỉ Capdon' and not x['Số tiền thanh toán']:continue
    d=dt.datetime.strptime(x['Ngày thanh toán'][:10],'%Y-%m-%d');code=x['Code sale']
    t=tiers_num(code);ai=agent_of(code,mi(d)) if re.fullmatch(r'\d+',str(code or '')) else -1
    if ai<0 and x['Tên sale'] and canon(x['Tên sale']) in byn:ai=byn[canon(x['Tên sale'])]
    chn=A[ai][0] if ai>=0 else e('ch','H.O — chưa phân loại')
    q=ids3(t) if t else ((A[ai][3],A[ai][4],A[ai][5]) if ai>=0 else (e('q3','(Chưa gán)'),e('q2','(Chưa gán)'),e('q1','(Chưa gán)')))
    sp=str(x['Sản phẩm']);spi=dic['sp'].index(sp) if sp in dic['sp'] else UNK_SP
    lbi=e('lb',LBC.get(x['Loại bảo hiểm'],'Khác'));nb=NBHMAP.get(x['Đối tác nhà bảo hiểm'],x['Đối tác nhà bảo hiểm']);nbi=dic['nbh'].index(nb) if nb in dic['nbh'] else UNK_NBH
    on=1 if x['Nguồn cấp đơn'] in('Cả 2','Chỉ DB') else 0
    R.append([chn,lbi,spi,q[0],q[1],q[2],mi(d),d.day,round(float(x['Số tiền thanh toán'])),on,0,1 if x['Là đơn tái tục'] else 0,ai,nbi,1]);nfix['capdon']+=1
# 2b) payment thành công chưa có trong capdon
ABB=ch_i('ABBank','Đối tác – ABBank')
AB_Q3=e('q3','ABBank – Chưa phân cấp')
first={}
for p in P:
    if p['TT thanh toan']!='Thành công' or p['Ma trang thai HD']=='-1':continue
    d=pdate(p['Ngay thanh toan']);code=(p['Ma sale'] or '').strip()
    isE=not re.fullmatch(r'\d+',code)
    if not isE and d.strftime('%Y-%m-%d')<=BASE_CUT:continue          # kênh cũ: giữ số base đến ngày chốt
    if p['Ma HD Affina'] in cd_ids:continue
    phi=round(num(p['So tien']))
    if phi<=0:continue
    tt=1 if p['Ma HD Affina'] in renew_ids else 0
    if isE:
        k=code.upper();s=S.get(k)
        kenh=(s['Kenh'] if s else 'ABBank – không rõ').strip();br=kenh.split(' / ')[0].strip() or 'ABBank';
        q2=e('q2',br);q1=e('q1',kenh)
        if k not in ag_code:
            A.append([ABB,-1,-1,AB_Q3,q2,q1,0,mi(d),0,1]);AN.append(canon(s['Ho ten']) if s else k);ag_code[k]=len(A)-1
        ai=ag_code[k]
        if mi(d)<A[ai][7]:A[ai][7]=mi(d)
        R.append([ABB,LB_OTHER,UNK_SP,A[ai][3],A[ai][4],A[ai][5],mi(d),d.day,phi,1,0,tt,ai,UNK_NBH,1]);nfix['abbank']+=1
    else:
        t=tiers_num(code);ai=agent_of(code,mi(d))
        if ai<0:
            r=HRX.rows.get(k9(code));nm_=canon(r['Họ tên']) if r is not None else code
            chn=e('ch',HRCH.get(str(r['Channel']) if r is not None else '','H.O — chưa phân loại'))
            q=ids3(t) if t else (e('q3','(Chưa gán)'),e('q2','(Chưa gán)'),e('q1','(Chưa gán)'))
            A.append([chn,-1,-1,q[0],q[1],q[2],0,mi(d),0,1]);AN.append(nm_);ai=len(A)-1;ag_code[k9(code)]=ai;nfix['agent_moi']+=1
        chn=A[ai][0];q=ids3(t) if t else (A[ai][3],A[ai][4],A[ai][5])
        R.append([chn,LB_OTHER,UNK_SP,q[0],q[1],q[2],mi(d),d.day,phi,1,0,tt,ai,UNK_NBH,1]);nfix['online_so']+=1
mx=max(pdate(p['Ngay thanh toan']) for p in P if p['TT thanh toan']=='Thành công')
B['asof']=mx.strftime('%Y-%m-%d')
from zoneinfo import ZoneInfo
B['upd']=dt.datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).strftime('%Y-%m-%d %H:%M')
B['note']='Online đến '+mx.strftime('%d/%m')+' · Offline/SME đến 02/12 (chưa có dữ liệu cấp đơn mới) · Đơn mới từ 03/12 chưa có tên sản phẩm'
assert len(QT['q3'])==len(dic['q3']) and len(QT['q2'])==len(dic['q2']) and len(QT['q1'])==len(dic['q1'])
assert len(A)==len(AN)
open('build/data.js','w').write(json.dumps(B,ensure_ascii=False,separators=(',',':')))
print('asof',B['asof'],'chờ cấp',nck,dict(nfix),'R',len(R),'A',len(A))
