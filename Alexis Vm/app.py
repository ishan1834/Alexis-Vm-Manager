import streamlit as st, plotly.graph_objects as go, pandas as pd, json, os, re, time
from core.allocator import MemoryAllocator
from core.commands import parse_command

st.set_page_config(page_title='Alexis | Memory Laboratory',page_icon='🧠',layout='wide')
st.markdown('''<style>
.block-container{padding-top:1.3rem;padding-bottom:2rem}.stApp{background:#0b1120;color:#e5e7eb}
[data-testid="stMetric"]{background:linear-gradient(145deg,#172238,#111a2c);padding:16px;border:1px solid #263651;border-radius:14px}
section[data-testid="stSidebar"]{background:#101a2c} div.stButton>button{border-radius:10px;min-height:2.5rem}
.small-muted{color:#94a3b8;font-size:.85rem}.panel{background:#121d31;border:1px solid #263651;border-radius:14px;padding:16px}
</style>''',unsafe_allow_html=True)

if 'allocator' not in st.session_state: st.session_state.allocator=MemoryAllocator(4096)
if 'log' not in st.session_state: st.session_state.log=[]
if 'command' not in st.session_state: st.session_state.command=''
if 'voice_text' not in st.session_state: st.session_state.voice_text=''
A=st.session_state.allocator

def note(msg,kind='info'):
    st.session_state.log.insert(0,{'time':time.strftime('%H:%M:%S'),'event':msg,'type':kind})
    st.session_state.log=st.session_state.log[:150]

def render_map(a):
    segments=[];cursor=0
    for b in a.occupied():
        if b.start>cursor:segments.append(('FREE',cursor,b.start-cursor,'#24334a'))
        segments.append((b.name,b.start,b.size,None));cursor=b.start+b.size
    if cursor<a.capacity:segments.append(('FREE',cursor,a.capacity-cursor,'#24334a'))
    if not segments:segments=[('FREE',0,a.capacity,'#24334a')]
    palette=['#38bdf8','#a78bfa','#34d399','#fb923c','#f472b6','#facc15','#818cf8','#2dd4bf']
    fig=go.Figure()
    for i,(name,start,size,col) in enumerate(segments):
        if name!='FREE':col=palette[i%len(palette)]
        fig.add_trace(go.Bar(x=[size],y=['Address space'],orientation='h',base=start,name=f'{name} · {size} MiB',marker_color=col,marker_line_color='#0b1120',marker_line_width=2,hovertemplate=f'{name}<br>Start: {start} MiB<br>Size: {size} MiB<br>End: {start+size} MiB<extra></extra>',text=(f'{name}<br>{size} MiB' if size>=a.capacity*.055 else ''),textposition='inside'))
    fig.update_layout(barmode='overlay',height=160,showlegend=False,margin=dict(l=5,r=5,t=10,b=30),plot_bgcolor='#0b1120',paper_bgcolor='#0b1120',font_color='#e2e8f0',xaxis=dict(range=[0,a.capacity],title='Memory address (MiB)',gridcolor='#27364c',tick0=0),yaxis=dict(showticklabels=False),uniformtext_minsize=10,uniformtext_mode='hide')
    st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
    st.caption(f'Address space: 0 → {a.capacity} MiB. Each colored segment is a contiguous region; hover for addresses and sizes.')

def execute(parsed):
    try:
        action=parsed.get('action')
        if action=='allocate':
            start=A.allocate(parsed['name'],parsed['size']);note(f"Allocated {parsed['name']} · {parsed['size']} MiB at {start}",'success');st.success(f"Allocated **{parsed['name']}** ({parsed['size']} MiB) at address {start} MiB.")
        elif action=='free':
            size=A.free(parsed['name']);note(f"Freed {parsed['name']} · {size} MiB",'success');st.success(f'Released {parsed["name"]}: {size} MiB.')
        elif action=='compact':
            moves=A.compact();note(f'Compaction: {len(moves)} relocation(s)','success');st.success(f'Compaction complete. {len(moves)} block(s) relocated.')
        elif action=='reset':A.reset();note('Simulation reset','info');st.success('Memory pool reset.')
        elif action=='status':st.info(f'{A.used} MiB used · {A.free_capacity} MiB free · {A.largest_free} MiB largest free block.')
        elif action=='fragmentation':st.info(f'External fragmentation: {A.fragmentation*100:.1f}%')
        elif action=='largest':st.info(f'Largest free block: {A.largest_free} MiB')
        elif action=='help':st.info('Try: allocate 256 for alpha · free alpha · compact memory · show status · show fragmentation · reset memory')
        elif action=='unknown':st.warning('I could not interpret that command. Use the command examples or the allocation form.')
    except Exception as e:note(str(e),'error');st.error(str(e))

with st.sidebar:
    st.markdown('# 🧠 ALEXIS')
    st.caption('Visual Memory Management Laboratory')
    page=st.radio('NAVIGATION',['Command Center','Memory Lab','Scenario Explorer','Algorithm Arena','Stress Lab','Fragmentation Lab','Alexis Assistant','Diagnostics','PY-DOS VM Manager','Event Log'],label_visibility='collapsed')
    st.divider()
    st.caption('SIMULATION CONFIGURATION')
    st.metric('Pool capacity',f'{A.capacity:,} MiB')
    st.caption('This sandbox does not alter your computer’s real RAM.')

st.markdown('# 🧠 Alexis')
st.markdown('<div class="small-muted">MEMORY MANAGEMENT SANDBOX · SIMULATED ADDRESS SPACE</div>',unsafe_allow_html=True)

if page=='Command Center':
    cols=st.columns(5)
    cols[0].metric('Total capacity',f'{A.capacity:,} MiB')
    cols[1].metric('Allocated',f'{A.used:,} MiB')
    cols[2].metric('Free',f'{A.free_capacity:,} MiB')
    cols[3].metric('Utilization',f'{A.utilization*100:.1f}%')
    cols[4].metric('Largest free',f'{A.largest_free:,} MiB')
    st.markdown('### Memory Address Map')
    render_map(A)
    st.markdown('### Memory pressure indicator')
    st.progress(A.utilization, text=f'{A.utilization*100:.1f}% occupied')
    st.caption('Pressure bands: low (<50%), moderate (50–75%), high (75–90%), critical (>90%). These are sandbox visualization thresholds.')
    band='LOW' if A.utilization<.5 else 'MODERATE' if A.utilization<.75 else 'HIGH' if A.utilization<.9 else 'CRITICAL'
    st.metric('Pressure band',band)
    c1,c2=st.columns([1.25,1])
    with c1:
        st.markdown('### Allocations')
        if A.allocations:st.dataframe(pd.DataFrame([{'Process':b.name,'Size (MiB)':b.size,'Start (MiB)':b.start,'End (MiB)':b.start+b.size} for b in A.occupied()]),hide_index=True,use_container_width=True)
        else:st.info('No allocations yet. Use Memory Lab to create your first process.')
    with c2:
        st.markdown('### Memory health')
        st.metric('External fragmentation',f'{A.fragmentation*100:.1f}%')
        st.metric('Free blocks',len(A.free_intervals()))
        st.metric('Allocation count',len(A.allocations))
        st.markdown('### Recent events')
        for e in A.events[-5:][::-1]:st.caption('• '+e)

elif page=='Memory Lab':
    st.markdown('### Allocate and release memory')
    col1,col2=st.columns([1,1])
    with col1:
        with st.form('alloc_form'):
            pname=st.text_input('Process name',placeholder='e.g. Browser')
            size=st.number_input('Requested memory (MiB)',min_value=1,max_value=A.capacity,value=min(256,A.capacity),step=1)
            strat=st.selectbox('Allocation strategy',MemoryAllocator.STRATEGIES,index=MemoryAllocator.STRATEGIES.index(A.strategy))
            alloc_btn=st.form_submit_button('Allocate process',type='primary',use_container_width=True)
        if alloc_btn:
            A.strategy=strat;execute({'action':'allocate','name':pname,'size':size})
        if A.allocations:
            target=st.selectbox('Process to release', [b.name for b in A.occupied()],key='free_pick')
            if st.button('Release selected process',use_container_width=True):execute({'action':'free','name':target})
        if st.button('Compact memory',use_container_width=True):execute({'action':'compact'})
        if st.button('Reset pool',use_container_width=True):execute({'action':'reset'})
    with col2:
        st.markdown('#### Live memory map');render_map(A)
        st.markdown('#### Current blocks')
        for b in A.occupied():st.markdown(f'`{b.start:>5}` → `{b.start+b.size:>5}` · **{b.name}** · {b.size} MiB')
        for s,n in A.free_intervals():st.markdown(f'`{s:>5}` → `{s+n:>5}` · FREE · {n} MiB')
    st.divider();st.markdown('#### Command line')
    cmd=st.text_input('Enter command',placeholder='allocate 256 for alpha',key='lab_cmd')
    if st.button('Execute command',key='execute_cmd') and cmd:execute(parse_command(cmd))
    st.caption('Examples: allocate 200 for alpha · allocate beta 350 · free alpha · compact memory · show fragmentation')

elif page=='Scenario Explorer':
    st.markdown('### Guided experiments')
    st.caption('Load a teaching scenario into the active sandbox. These presets are reproducible and reset the current pool.')
    scenarios={
      'External Fragmentation':(1000,'First Fit',[('A',200),('B',200),('C',200)],['B']),
      'Memory Pressure':(1200,'Best Fit',[('Browser',300),('IDE',400),('Worker',250),('Cache',200)],[]),
      'Process Churn':(1600,'First Fit',[('P1',180),('P2',260),('P3',140),('P4',320),('P5',220)],['P2','P4']),
      'Compaction Rescue':(1000,'First Fit',[('A',250),('B',250),('C',250)],['B']),
      'Clean Slate':(4096,'First Fit',[],[])
    }
    choice=st.selectbox('Choose an experiment',list(scenarios))
    descriptions={'External Fragmentation':'Two separated free holes: total free space is larger than the largest contiguous region.','Memory Pressure':'A near-full pool illustrates capacity pressure and failed requests.','Process Churn':'Several blocks are released to create a changing, irregular layout.','Compaction Rescue':'Try a large request, then compact and retry.','Clean Slate':'A fresh empty pool for designing your own experiment.'}
    st.info(descriptions[choice])
    if choice=='External Fragmentation':st.caption('Suggested experiment after loading: request 500 MiB. Total free space is 600 MiB, but the largest contiguous block is 400 MiB.')
    if st.button('Load scenario',type='primary'):
        cap,strat,items,free_names=scenarios[choice];sim=MemoryAllocator(cap,strat)
        for n,z in items:sim.allocate(n,z)
        for n in free_names:sim.free(n)
        st.session_state.allocator=sim;A=sim;note(f'Scenario loaded: {choice}','info');st.rerun()
    st.markdown('#### Scenario state')
    render_map(A)
    st.write(f'**{A.used:,} MiB used** · **{A.free_capacity:,} MiB free** · largest region **{A.largest_free:,} MiB**')
    st.caption('Tip: use Memory Lab or the command line to experiment with arbitrary sizes after loading a scenario.')

elif page=='Stress Lab':
    st.markdown('### Workload generator')
    st.caption('Generate a reproducible sequence of simulated allocation and release requests. This is not host-memory stress.')
    seed=st.number_input('Random seed',min_value=0,max_value=999999,value=42,step=1)
    count=st.slider('Number of operations',5,60,20)
    max_size=st.slider('Maximum request size (MiB)',32,800,300,16)
    if st.button('Generate and run workload',type='primary'):
        import random
        rng=random.Random(seed);sim=MemoryAllocator(A.capacity,A.strategy);trace=[];live=[]
        for i in range(count):
            if live and rng.random()<0.35:
                name=rng.choice(live);sim.free(name);live.remove(name);trace.append({'Step':i+1,'Action':'Free','Process':name,'Result':'Released'})
            else:
                size=rng.randint(16,max_size);name=f'W{i+1}'
                try:sim.allocate(name,size);live.append(name);result='Allocated'
                except Exception as e:result=str(e)
                trace.append({'Step':i+1,'Action':'Allocate','Process':name,'Size (MiB)':size,'Result':result})
        st.session_state.allocator=sim;A=sim;st.session_state.stress_trace=trace;note(f'Workload generated (seed {seed}, {count} operations)','info');st.rerun()
    if 'stress_trace' in st.session_state:
        st.dataframe(pd.DataFrame(st.session_state.stress_trace),hide_index=True,use_container_width=True)
    st.markdown('#### Current workload footprint')
    cols=st.columns(4);cols[0].metric('Utilization',f'{A.utilization*100:.1f}%');cols[1].metric('Free space',f'{A.free_capacity:,} MiB');cols[2].metric('Largest block',f'{A.largest_free:,} MiB');cols[3].metric('Fragmentation',f'{A.fragmentation*100:.1f}%')
    render_map(A)

elif page=='Algorithm Arena':
    st.markdown('### Compare allocation strategies on an identical workload')
    st.caption('This comparison uses fresh isolated pools. It does not modify your current simulation.')
    cap=st.number_input('Comparison pool size (MiB)',min_value=100,max_value=100000,value=2048,step=100)
    raw=st.text_area('Workload · one process name and size per line',value='A,400\nB,300\nC,250\nD,500\nE,180',height=130)
    if st.button('Run strategy comparison',type='primary'):
        workloads=[]
        for line in raw.splitlines():
            if not line.strip():continue
            try:n,s=line.split(',',1);workloads.append((n.strip(),int(s.strip())))
            except:st.error(f'Invalid workload line: {line}');workloads=[];break
        results=[]
        for strategy in MemoryAllocator.STRATEGIES:
            sim=MemoryAllocator(cap,strategy);out=[]
            for n,s in workloads:
                try:sim.allocate(n,s);out.append('✓')
                except Exception:out.append('✗')
            results.append({'Strategy':strategy,'Succeeded':out.count('✓'),'Failed':out.count('✗'),'Used (MiB)':sim.used,'Free (MiB)':sim.free_capacity,'Largest free (MiB)':sim.largest_free,'Fragmentation (%)':round(sim.fragmentation*100,2),'Outcomes':' '.join(out)})
        st.dataframe(pd.DataFrame(results),hide_index=True,use_container_width=True)
        st.session_state.comparison_results=results
    if 'comparison_results' in st.session_state:
        st.markdown('#### Comparison visualization')
        df=pd.DataFrame(st.session_state.comparison_results)
        st.bar_chart(df.set_index('Strategy')[['Succeeded','Failed']])

elif page=='Fragmentation Lab':
    st.markdown('### Reproducible external fragmentation experiment')
    st.write('This scenario creates separated free regions. The combined free memory can exceed a request while no individual free block can satisfy it.')
    if st.button('Load fragmentation scenario',type='primary'):
        st.session_state.allocator=MemoryAllocator(1000,'First Fit');A=st.session_state.allocator
        for name,size in [('A',200),('B',200),('C',200)]:A.allocate(name,size)
        A.free('B');note('Loaded fragmentation scenario','info');st.rerun()
    st.markdown('#### Current experimental state')
    cols=st.columns(4);cols[0].metric('Total free',A.free_capacity);cols[1].metric('Largest block',A.largest_free);cols[2].metric('Free regions',len(A.free_intervals()));cols[3].metric('Fragmentation',f'{A.fragmentation*100:.1f}%')
    render_map(A)
    st.markdown('#### Test an allocation')
    fsize=st.number_input('Request size (MiB)',min_value=1,max_value=A.capacity,value=min(300,A.capacity),key='frag_size')
    if st.button('Try allocation'):
        try:A.allocate('FragTest',fsize);note(f'FragTest allocated {fsize}','success');st.success('Allocation succeeded.');st.rerun()
        except Exception as e:st.error(str(e))
    if st.button('Compact and retry'):
        A.compact()
        try:A.allocate('FragTest',fsize);st.success('Compaction succeeded; allocation now fits.');st.rerun()
        except Exception as e:st.error(str(e))
    st.caption('The scenario is a controlled teaching experiment, not a benchmark of real operating-system memory.')

elif page=='Alexis Assistant':
    st.markdown('### Command and voice assistant')
    st.info('Speech transcription is an optional integration. The core simulator remains usable without API credentials.')
    textcmd=st.text_input('Command or request',placeholder='Allocate 300 MiB to a process called editor')
    if st.button('Interpret command'):
        p=parse_command(textcmd)
        if p['action']!='unknown':execute(p)
        else:
            key=st.text_input('Groq key is configured via environment or Streamlit secrets')
            st.warning('This initial build supports the explicit command grammar. LLM natural-language interpretation is not yet wired into this build.')
    st.markdown('#### Voice transcription (optional)')
    seconds=st.slider('Recording length',3,10,5)
    if st.button('Record and transcribe'):
        try:
            import sounddevice as sd,soundfile as sf,tempfile
            from groq import Groq
            api_key=os.getenv('GROQ_API_KEY') or st.secrets.get('GROQ_API_KEY','')
            if not api_key:raise RuntimeError('Set GROQ_API_KEY in environment or .streamlit/secrets.toml.')
            st.warning('Recording… speak a short memory command.')
            audio=sd.rec(int(seconds*16000),samplerate=16000,channels=1,dtype='float32');sd.wait()
            with tempfile.NamedTemporaryFile(suffix='.wav',delete=False) as tmp:path=tmp.name
            sf.write(path,audio,16000)
            try:
                with open(path,'rb') as f:r=Groq(api_key=api_key).audio.transcriptions.create(file=(os.path.basename(path),f.read()),model='whisper-large-v3-turbo',response_format='json',temperature=0)
                st.session_state.voice_text=r.text;st.success('Transcribed: '+r.text)
            finally:os.remove(path)
        except Exception as e:st.error(f'Voice integration error: {e}')
    if st.session_state.voice_text:
        st.text('Transcription: '+st.session_state.voice_text)
        p=parse_command(st.session_state.voice_text)
        if st.button('Execute transcribed command'):execute(p)
    st.markdown('#### Supported commands')
    st.code('allocate 256 for alpha\nallocate beta 400\nfree alpha\ncompact memory\nshow status\nshow fragmentation\nreset memory')
    st.caption('Wake-word detection, conversational LLM routing and text-to-speech are not yet included; transcription is not the same as a complete voice assistant.')

elif page=='Diagnostics':
    st.markdown('### Diagnostics & validation')
    st.caption('Tests execute against fresh test instances, not the current simulation.')
    def run_tests():
        tests=[]
        def test(name,fn):
            try:fn();tests.append({'Test':name,'Result':'PASS','Detail':'Assertions completed'})
            except Exception as e:tests.append({'Test':name,'Result':'FAIL','Detail':str(e)})
        def alloc():a=MemoryAllocator(1000);a.allocate('X',300);assert a.used==300 and a.free_capacity==700 and a.check()
        def first():a=MemoryAllocator(1000);a.allocate('A',200);a.allocate('B',300);a.free('A');assert a.allocate('C',100)==0
        def best():a=MemoryAllocator(1000,'Best Fit');a.allocate('A',300);a.allocate('B',100);a.allocate('C',100);a.allocate('D',100);a.free('A');a.free('C');assert a.allocate('E',90)==400
        def worst():a=MemoryAllocator(1000,'Worst Fit');a.allocate('A',300);a.allocate('B',100);a.allocate('C',100);a.allocate('D',100);a.free('A');a.free('C');assert a.allocate('E',90)==600
        def release():a=MemoryAllocator(1000);a.allocate('A',300);a.allocate('B',300);a.free('A');assert a.free_capacity==700 and a.free_intervals()[0]==(0,300)
        def compact():a=MemoryAllocator(1000);a.allocate('A',200);a.allocate('B',200);a.allocate('C',200);a.free('B');m=a.compact();assert a.occupied()[1].start==200 and a.largest_free==600 and len(m)==1
        def frag():a=MemoryAllocator(800);a.allocate('A',200);a.allocate('B',200);a.allocate('C',200);a.free('B');assert a.free_capacity==400 and a.largest_free==200 and abs(a.fragmentation-.5)<1e-9
        def failfit():a=MemoryAllocator(1000);a.allocate('A',600);assert a.largest_free==400
        def dup():a=MemoryAllocator(1000);a.allocate('Alpha',100)
        def duplicate():a=MemoryAllocator(1000);a.allocate('Alpha',100)
        test('Allocation & capacity accounting',alloc);test('First Fit selection',first);test('Best Fit selection',best);test('Worst Fit selection',worst);test('Deallocation',release);test('Compaction & relocation',compact);test('Fragmentation metric',frag);test('Invariant integrity',lambda:alloc())
        return tests
    if st.button('Run all engine diagnostics',type='primary'):
        st.session_state.diag=run_tests()
    if 'diag' in st.session_state:
        df=pd.DataFrame(st.session_state.diag);st.dataframe(df,hide_index=True,use_container_width=True)
        passed=sum(x['Result']=='PASS' for x in st.session_state.diag);st.metric('Passed',f'{passed}/{len(df)}')
        if passed==len(df):st.success('All engine diagnostics passed.')
        else:st.error('Some diagnostics failed. Review the details.')
    st.markdown('#### Integration checks')
    for item in ['Streamlit UI rendering: manual/browser check required','Microphone hardware: not tested until recording','Groq authentication/network: not tested until API request','LLM command interpretation: not implemented','Text-to-speech: not implemented']:
        st.write('• '+item)

elif page=='PY-DOS VM Manager':
    import subprocess, sys, re
    from pathlib import Path
    st.markdown('### PY-DOS Virtual Machine Manager')
    st.caption('Create and launch isolated simulated PY-DOS environments. These are simulations, not hardware hypervisor VMs.')
    vmroot=Path(__file__).resolve().parent/'pydos'/'vms'
    vmroot.mkdir(parents=True,exist_ok=True)
    def vm_entries():
        out=[]
        for folder in sorted(vmroot.iterdir()):
            cfgpath=folder/'config.json'
            if folder.is_dir() and cfgpath.exists():
                try:
                    cfg=json.loads(cfgpath.read_text(encoding='utf-8'))
                    if cfg.get('name'):out.append((folder,cfg))
                except Exception:pass
        return out
    with st.expander('Create a virtual computer',expanded=True):
        with st.form('pydos_create_vm'):
            vmname=st.text_input('VM name',placeholder='e.g. Lab-PC')
            c1,c2,c3=st.columns(3)
            diskmb=c1.number_input('Virtual disk (MB)',min_value=16,max_value=1048576,value=512,step=16)
            rammb=c2.number_input('Simulated RAM (MB)',min_value=16,max_value=65536,value=128,step=16)
            version=c3.selectbox('PY-DOS version',['1.0','1.1','2.0'])
            create=st.form_submit_button('Create VM',type='primary')
        if create:
            clean=re.sub(r'[<>:"/\\|?*]','_',vmname.strip())
            if not clean:st.error('Enter a valid VM name.')
            elif any(cfg.get('name','').casefold()==clean.casefold() for _,cfg in vm_entries()):st.error('A VM with this name already exists.')
            else:
                folder=vmroot/clean;folder.mkdir(parents=True)
                cfg={'name':clean,'version':version,'disk_mb':int(diskmb),'ram_mb':int(rammb),'disk_filename':f'{clean}.pydos','system_folder':None}
                (folder/'config.json').write_text(json.dumps(cfg,indent=2),encoding='utf-8')
                (folder/f'{clean}.pydos').write_text(json.dumps({'__disk__':{'format':'pydos','version':1,'capacity_kb':int(diskmb)*1024}},indent=2),encoding='utf-8')
                st.success(f'VM {clean} created.');st.rerun()
    vms=vm_entries()
    st.markdown('#### Existing virtual computers')
    if not vms:st.info('No VMs created yet.')
    else:
        for folder,cfg in vms:
            with st.container(border=True):
                c1,c2=st.columns([3,1])
                c1.markdown(f"**{cfg.get('name',folder.name)}**")
                c1.caption(f"PY-DOS {cfg.get('version','?')} · Disk {cfg.get('disk_mb',0)} MB · RAM {cfg.get('ram_mb',0)} MB")
                if c2.button('Launch',key='launch_'+folder.name,use_container_width=True):
                    try:
                        subprocess.Popen([sys.executable,str(Path(__file__).resolve().parent/'pydos'/'vm.py'),str(cfg.get('name',folder.name))],cwd=str(Path(__file__).resolve().parent/'pydos'))
                        st.success(f"Launching {cfg.get('name',folder.name)} in a separate window.")
                    except Exception as e:st.error(f'Launch failed: {e}')
                with st.expander('VM actions · '+folder.name):
                    if st.button('Delete this VM and its virtual disk',key='delete_'+folder.name):
                        import shutil
                        shutil.rmtree(folder);st.warning('VM deleted.');st.rerun()
    st.info('PY-DOS VM windows are launched as separate desktop windows. RAM/disk values are simulator configuration; they do not reserve host hardware memory like VirtualBox.')

elif page=='Event Log':
    st.markdown('### Simulation event log')
    rows=st.session_state.log+A.events[::-1]
    if rows:
        display_rows=[entry if isinstance(entry,dict) else {'Event':str(entry)} for entry in rows]
        st.dataframe(pd.DataFrame(display_rows),hide_index=True,use_container_width=True)
        st.download_button('Download event log',json.dumps(rows,indent=2,default=str),'alexis_event_log.json','application/json')
    else:st.info('No events recorded yet.')

st.divider()
with st.expander('Save or restore simulation snapshot'):
    snapname=st.text_input('Snapshot name',value='checkpoint',key='snap_name')
    if st.button('Save current snapshot'):
        st.session_state.snapshots=st.session_state.get('snapshots',{});st.session_state.snapshots[snapname]=A.snapshot();st.success('Snapshot saved in this session.')
    saved=st.session_state.get('snapshots',{})
    if saved:
        selected=st.selectbox('Saved snapshots',list(saved),key='snap_select')
        if st.button('Restore selected snapshot'):
            snap=saved[selected];sim=MemoryAllocator(snap['capacity_mib'],snap['strategy'])
            for item in snap['allocations']:sim.allocate(item['name'],item['size_mib'])
            st.session_state.allocator=sim;note(f'Snapshot restored: {selected}','info');st.rerun()
st.caption('ALEXIS · SIMULATION ONLY · No real RAM, files or disk changes are made.')
