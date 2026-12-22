/* Progressive enhancement: multilingual dataset discovery, details, pagination and navigation */
(() => {
  'use strict';
  const $ = (s, r=document) => r.querySelector(s);
  const $$ = (s, r=document) => [...r.querySelectorAll(s)];
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const faDigits = n => Number(n||0).toLocaleString(document.documentElement.lang === 'prs' ? 'fa-AF' : 'fa-IR');
  const domainFa = {'AFG-01':'جغرافیا و زیرساخت','AFG-02':'سلامت، آموزش و امور بشردوستانه','AFG-03':'کشاورزی، محیط‌زیست و اقلیم','AFG-04':'زبان‌ها و هوش مصنوعی','AFG-05':'فرهنگ، میراث و ورزش','AFG-06':'اقتصاد و جمعیت'};
  const domainPrs = {'AFG-01':'جغرافیا و زیربنا','AFG-02':'صحت، آموزش و امور بشردوستانه','AFG-03':'زراعت، محیط زیست و اقلیم','AFG-04':'زبان‌ها و هوش مصنوعی','AFG-05':'تاریخ، فرهنگ و ورزش','AFG-06':'نفوس و اقتصاد'};
  const catFa = {'Geography':'جغرافیا','Natural hazards':'مخاطرات طبیعی','Health':'سلامت','Education':'آموزش','Climate':'اقلیم','Agriculture':'کشاورزی','Economy':'اقتصاد','Demographics':'جمعیت','Culture':'فرهنگ','Language':'زبان','Research':'پژوهش'};
  const catPrs = {'Geography':'جغرافیا','Natural hazards':'خطرهای طبیعی','Health':'صحت','Education':'آموزش','Climate':'اقلیم','Agriculture':'زراعت','Economy':'اقتصاد','Demographics':'نفوس','Culture':'فرهنگ','Language':'زبان','Research':'پژوهش'};
  const prsLabels = {
    'Raw + database bundled':'فایل خام و پایگاه داده شامل است',
    'Processed payload available':'فایل پردازش‌شده موجود است',
    'Catalogue reference only':'فقط ارجاع فهرست',
    'Dataset ID':'شناسه مجموعه‌داده', 'Domain':'حوزه', 'Category':'دسته‌بندی',
    'Publisher':'ناشر / نهاد', 'Records':'تعداد رکوردها', 'Verification grade':'درجه بررسی',
    'License':'جواز استفاده', 'Availability':'وضعیت دسترسی', 'Review required':'نیازمند بررسی',
    'A transparent record of the dataset, its origin, reuse terms and local availability.':'نمای روشن مجموعه‌داده، منبع، شرایط استفاده دوباره و دسترسی محلی.',
    'Open original source ↗':'گشودن منبع اصلی ↗', 'Copy dataset ID':'کاپی شناسه مجموعه‌داده',
    'Important: a catalogue entry does not automatically mean the original source file is bundled or freely redistributable. Check the source licence before reuse.':'مهم: ثبت در فهرست به این معنا نیست که فایل اصلی شامل مخزن است یا بازنشر آن آزاد می‌باشد. پیش از استفاده دوباره، جواز منبع را بررسی کنید.',
    'Copied':'کاپی شد', 'Sort results':'ترتیب نتایج', 'Original order':'ترتیب اصلی',
    'Most records first':'نخست بیشترین رکورد', 'Fewest records first':'نخست کمترین رکورد',
    'Name A–Z':'نام از الف تا ی', 'File availability':'موجودبودن فایل', 'All entries':'همه موارد',
    'Raw files bundled':'فایل‌های خام شامل است', 'Processed files':'فایل‌های پردازش‌شده',
    'Catalogue only':'فقط فهرست', 'Raw + DB':'خام + پایگاه داده', 'Processed':'پردازش‌شده',
    'Details':'جزئیات', '← Previous':'→ پیشین', 'Next →':'بعدی ←',
    'Catalogued':'ثبت‌شده در فهرست', 'Processed files':'فایل‌های پردازش‌شده',
    'Raw bundled':'فایل خام شامل است'
  };
  let page=1, pageSize=20, sortMode='default', availability='all';
  let detailRoot, pager, extraFilter;
  const isFa = () => document.documentElement.lang === 'fa';
  const isPrs = () => document.documentElement.lang === 'prs';
  const label = (en,fa) => {
    if(isPrs()){
      const count=en.match(/^(\d+) \/ (\d+) datasets$/);
      if(count)return `${faDigits(count[1])} از ${faDigits(count[2])} مجموعه‌داده`;
      const pageLabel=en.match(/^Page (\d+) of (\d+)$/);
      if(pageLabel)return `صفحه ${faDigits(pageLabel[1])} از ${faDigits(pageLabel[2])}`;
      return prsLabels[en]||fa;
    }
    return isFa()?fa:en;
  };
  function setupNavigation(){
    if(!$('#afg-scroll-progress')){
      const p=document.createElement('div');p.id='afg-scroll-progress';document.body.append(p);
      const b=document.createElement('button');b.id='afg-back-top';b.type='button';b.setAttribute('aria-label','Back to top');b.textContent='↑';b.addEventListener('click',()=>window.scrollTo({top:0,behavior:'smooth'}));document.body.append(b);
      const update=()=>{const max=document.documentElement.scrollHeight-innerHeight;p.style.width=(max>0?scrollY/max*100:0)+'%';b.classList.toggle('visible',scrollY>500)};
      addEventListener('scroll',update,{passive:true});addEventListener('resize',update);update();
    }
  }
  function setupDetail(){
    if($('#dataset-detail-backdrop')) return;
    detailRoot=document.createElement('div');detailRoot.id='dataset-detail-backdrop';detailRoot.setAttribute('role','presentation');
    detailRoot.innerHTML='<section id="dataset-detail" role="dialog" aria-modal="true" aria-labelledby="dataset-detail-title"><header style="display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:1.2rem 1.3rem;border-bottom:1px solid rgba(255,255,255,.1)"><div><div style="font-size:.68rem;color:#d4af37;letter-spacing:.12em;text-transform:uppercase">Dataset profile · پروفایل دیتاست</div><h2 id="dataset-detail-title" style="font-size:1.05rem;font-weight:800;color:#fff;margin-top:.35rem">Dataset details</h2></div><button id="dataset-detail-close" type="button" aria-label="Close" style="border:1px solid rgba(255,255,255,.15);border-radius:.6rem;padding:.4rem .7rem;color:#fff">✕</button></header><div id="dataset-detail-content" style="padding:1.2rem 1.3rem"></div></section>';
    document.body.append(detailRoot);
    $('#dataset-detail-close').addEventListener('click',closeDetail);
    detailRoot.addEventListener('click',e=>{if(e.target===detailRoot)closeDetail()});
    addEventListener('keydown',e=>{if(e.key==='Escape')closeDetail()});
  }
  function closeDetail(){detailRoot?.classList.remove('open')}
  function openDetail(d){
    setupDetail();
    const raw=!!Number(d.raw_file_available), processed=!!Number(d.processed_file_available);
    const status=raw?label('Raw + database bundled','فایل خام + پایگاه داده'):processed?label('Processed payload available','داده پردازش‌شده موجود'):label('Catalogue reference only','فقط رکورد کاتالوگ');
    const cells=[
      [label('Dataset ID','شناسه دیتاست'),d.dataset_id],
      [label('Domain','حوزه'),(isFa()?domainFa[d.section_id]||d.section_id:isPrs()?domainPrs[d.section_id]||d.section_id:d.section_id+' · '+(d.section_name||''))],
      [label('Category','دسته‌بندی'),(isFa()?catFa[d.category]||d.category:isPrs()?catPrs[d.category]||d.category:d.category)],
      [label('Publisher','ناشر / سازمان'),d.publisher],
      [label('Records','تعداد رکوردها'),Number(d.record_count||0).toLocaleString(isPrs()?'fa-AF':isFa()?'fa-IR':'en-US')],
      [label('Verification grade','درجه اعتبارسنجی'),d.verification_status||'—'],
      [label('License','مجوز استفاده'),d.license||label('Review required','نیازمند بررسی')],
      [label('Availability','وضعیت دسترسی'),status]
    ];
    $('#dataset-detail-title').textContent=d.title||d.dataset_id;
    $('#dataset-detail-content').innerHTML='<p class="detail-description" style="margin-bottom:1rem">'+esc(label('A transparent record of the dataset, its origin, reuse terms and local availability.','نمایی شفاف از مشخصات دیتاست، منبع، شرایط استفاده و وضعیت فایل‌های موجود در پروژه.'))+'</p><div class="detail-grid">'+cells.map(([k,v])=>'<div class="detail-cell"><div class="detail-label">'+esc(k)+'</div><div class="detail-value">'+esc(v||'—')+'</div></div>').join('')+'</div><div style="display:flex;gap:.6rem;flex-wrap:wrap;margin-top:1rem">'+(d.source_url?'<a class="btn-primary" style="padding:.65rem .9rem;border-radius:.7rem;font-size:.78rem" href="'+esc(d.source_url)+'" target="_blank" rel="noopener noreferrer">'+esc(label('Open original source ↗','مشاهده منبع اصلی ↗'))+'</a>':'')+'<button id="copy-dataset-id" type="button" style="padding:.65rem .9rem;border-radius:.7rem;border:1px solid rgba(255,255,255,.16);color:#e2e8f0;font-size:.78rem">'+esc(label('Copy dataset ID','کپی شناسه دیتاست'))+'</button></div><p class="detail-description" style="margin-top:1rem">'+esc(label('Important: a catalogue entry does not automatically mean the original source file is bundled or freely redistributable. Check the source licence before reuse.','نکته: ثبت در کاتالوگ به معنی وجود فایل خام یا مجاز بودن بازنشر آن نیست. پیش از استفاده، مجوز منبع اصلی را بررسی کنید.'))+'</p>';
    $('#copy-dataset-id').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(d.dataset_id);$('#copy-dataset-id').textContent=label('Copied','کپی شد')}catch{}});
    detailRoot.classList.add('open');$('#dataset-detail-close').focus();
  }
  function ensureCatalogueTools(){
    const bar=$('#tab-catalogue > .card'); if(!bar||bar.dataset.enhanced) return;
    bar.dataset.enhanced='1';
    const tools=document.createElement('div');tools.className='catalogue-tools';
    tools.innerHTML='<label><span>'+label('Sort results','مرتب‌سازی نتایج')+'</span><select id="cat-sort"><option value="default">'+label('Original order','ترتیب اصلی')+'</option><option value="records-desc">'+label('Most records first','بیشترین رکورد')+'</option><option value="records-asc">'+label('Fewest records first','کمترین رکورد')+'</option><option value="name">'+label('Name A–Z','نام الف تا ی')+'</option></select></label><label><span>'+label('File availability','وضعیت فایل')+'</span><select id="cat-availability"><option value="all">'+label('All entries','همه موارد')+'</option><option value="raw">'+label('Raw files bundled','فایل خام موجود')+'</option><option value="processed">'+label('Processed files','فایل پردازش‌شده')+'</option><option value="catalogue">'+label('Catalogue only','فقط کاتالوگ')+'</option></select></label><label><span>'+label('Rows per page','تعداد در هر صفحه')+'</span><select id="cat-page-size"><option>10</option><option selected>20</option><option>50</option><option>100</option></select></label>';
    bar.append(tools);
    pager=document.createElement('div');pager.className='catalogue-pagination';pager.id='catalogue-pagination';
    const tableCard=$('#cat-table')?.parentElement;if(tableCard&&!$('#catalogue-pagination'))tableCard.after(pager);
    $('#cat-sort').addEventListener('change',e=>{sortMode=e.target.value;page=1;enhanceRows()});
    $('#cat-availability').addEventListener('change',e=>{availability=e.target.value;page=1;enhanceRows()});
    $('#cat-page-size').addEventListener('change',e=>{pageSize=Number(e.target.value)||20;page=1;enhanceRows()});
  }
  function enhanceRows(){
    const table=$('#cat-table');if(!table||typeof DATA==='undefined'||!DATA?.catalogue)return;
    const data=DATA.catalogue;
    const q=($('#cat-search')?.value||'').trim().toLowerCase();
    const domain=$('#cat-domain')?.value||'ALL';
    const rawOnly=$('#cat-raw-only')?.checked||false;
    let filtered=data.filter(d=>{
      if(domain!=='ALL'&&d.section_id!==domain)return false;
      if(rawOnly&&!Number(d.raw_file_available))return false;
      if(availability==='raw'&&!Number(d.raw_file_available))return false;
      if(availability==='processed'&&!Number(d.processed_file_available))return false;
      if(availability==='catalogue'&&(Number(d.raw_file_available)||Number(d.processed_file_available)))return false;
      const fa=domainFa[d.section_id]||'',cat=catFa[d.category]||'';
      const hay=[d.title,d.publisher,d.category,d.dataset_id,d.section_id,fa,cat].join(' ').toLowerCase();
      return !q||hay.includes(q);
    });
    if(sortMode==='records-desc')filtered.sort((a,b)=>(b.record_count||0)-(a.record_count||0));
    if(sortMode==='records-asc')filtered.sort((a,b)=>(a.record_count||0)-(b.record_count||0));
    if(sortMode==='name')filtered.sort((a,b)=>(a.title||'').localeCompare(b.title||''));
    const pages=Math.max(1,Math.ceil(filtered.length/pageSize));page=Math.min(page,pages);
    const start=(page-1)*pageSize,shown=filtered.slice(start,start+pageSize);
    const tbody=$('tbody',table)||table.appendChild(document.createElement('tbody'));
    tbody.innerHTML='';
    shown.forEach(d=>{
      const tr=document.createElement('tr');tr.className='border-t border-white/[0.06] hover:bg-white/[0.03]';
      const values=[d.dataset_id,d.section_id,d.title,d.publisher,d.license||'Review'];
      values.forEach((v,i)=>{const td=document.createElement('td');td.className=['p-3 font-mono text-xs text-[#f3d46b] whitespace-nowrap','p-3 text-xs text-slate-300','p-3 font-medium text-white','p-3 text-slate-300 text-xs','p-3 text-slate-400 text-xs'][i];td.textContent=v||'—';if(i===2&&d.source_url){const a=document.createElement('a');a.href=d.source_url;a.target='_blank';a.rel='noopener noreferrer';a.textContent=v;a.className='hover:text-emerald-400';td.textContent='';td.append(a)}tr.append(td)});
      const status=document.createElement('td');status.className='p-3 whitespace-nowrap';const chip=document.createElement('span');chip.className='px-2.5 py-0.5 rounded-full text-[11px] border '+(Number(d.raw_file_available)?'bg-emerald-500/15 text-emerald-300 border-emerald-500/30':Number(d.processed_file_available)?'bg-amber-500/10 text-amber-300 border-amber-500/30':'bg-white/5 text-slate-400 border-white/10');chip.textContent=Number(d.raw_file_available)?label('Raw + DB','خام + DB'):Number(d.processed_file_available)?label('Processed','پردازش‌شده'):label('Catalogue only','فقط کاتالوگ');status.append(chip);tr.append(status);
      const action=document.createElement('td');action.className='p-3 whitespace-nowrap';const btn=document.createElement('button');btn.type='button';btn.className='catalogue-detail-btn';btn.textContent=label('Details','جزئیات');btn.addEventListener("click",()=>{window.location.href="dataset.html?id="+encodeURIComponent(d.dataset_id)});action.append(btn);tr.append(action);tbody.append(tr);
    });
    $('#cat-count').textContent=label(filtered.length+' / '+data.length+' datasets',faDigits(filtered.length)+' از '+faDigits(data.length)+' دیتاست');
    if(pager){
      pager.innerHTML='';
      const prev=document.createElement('button');prev.textContent=label('← Previous','→ قبلی');prev.disabled=page<=1;prev.onclick=()=>{page--;enhanceRows()};pager.append(prev);
      const info=document.createElement('span');info.style.cssText='font-size:.72rem;color:#aab7c8;padding:0 .5rem';info.textContent=label('Page '+page+' of '+pages,'صفحه '+faDigits(page)+' از '+faDigits(pages));pager.append(info);
      const next=document.createElement('button');next.textContent=label('Next →','بعدی ←');next.disabled=page>=pages;next.onclick=()=>{page++;enhanceRows()};pager.append(next);
    }
  }
  function observeCatalogue(){
    ensureCatalogueTools();
    ['cat-search','cat-domain','cat-raw-only'].forEach(id=>{
      const el=$('#'+id); if(!el||el.dataset.enhancedListener)return;
      el.dataset.enhancedListener='1';
      el.addEventListener('input',()=>{page=1;enhanceRows()});
      el.addEventListener('change',()=>{page=1;enhanceRows()});
    });
    window.addEventListener('afg:data-ready',()=>{page=1;enhanceRows()});
  }
  function refreshChartLocale(){
    if(typeof DATA==='undefined'||!DATA||typeof charts==='undefined')return;
    const statusFa={modelled:'مدل‌سازی‌شده',reported:'گزارش‌شده',projection:'پیش‌بینی',actual:'واقعی',estimate:'برآورد'};
    const statusPrs={modelled:'مدل‌سازی‌شده',reported:'گزارش‌شده',projection:'پیش‌بینی',actual:'ثبت‌شده',estimate:'تخمین'};
    if(charts.domains){
    charts.domains.data.labels=DATA.domains.map(d=>isFa()?domainFa[d.section_id]||d.section_id:isPrs()?domainPrs[d.section_id]||d.section_id:d.section_id+' · '+d.section_name);
      charts.domains.data.datasets[0].label=label('Catalogued','ثبت‌شده در کاتالوگ');
      charts.domains.data.datasets[1].label=label('Processed files','فایل پردازش‌شده');
      charts.domains.data.datasets[2].label=label('Raw bundled','فایل خام موجود');
      charts.domains.options.plugins.legend.labels.color='#cbd5e1';
      charts.domains.update();
    }
    if(charts.status){
      charts.status.data.labels=DATA.obs_status.map(s=>isFa()?statusFa[s.status]||s.status:isPrs()?statusPrs[s.status]||s.status:s.status);
      charts.status.update();
    }
  }
  function observeLanguage(){
    const langObserver = new MutationObserver(() => {
      if (!$('#cat-sort')) return;
      const sortValues = [
        ['Original order','ترتیب اصلی'],
        ['Most records first','بیشترین رکورد'],
        ['Fewest records first','کمترین رکورد'],
        ['Name A–Z','نام الف تا ی']
      ];
      $$('#cat-sort option').forEach((option,index) => {
        if (sortValues[index]) option.textContent = label(...sortValues[index]);
      });
      const availabilityValues = [
        ['All entries','همه موارد'],
        ['Raw files bundled','فایل خام موجود'],
        ['Processed files','فایل پردازش‌شده'],
        ['Catalogue only','فقط کاتالوگ']
      ];
      $$('#cat-availability option').forEach((option,index) => {
        if (availabilityValues[index]) option.textContent = label(...availabilityValues[index]);
      });
      enhanceRows();
      refreshChartLocale();
    });
    langObserver.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['lang']
    });
  }
  function start(){
    setupNavigation();setupDetail();observeCatalogue();observeLanguage();
    const main=$('main');if(main){main.setAttribute('aria-label','Afghanistan open data dashboard');}
    document.querySelectorAll('a[target="_blank"]').forEach(a=>{if(!a.rel.includes('noopener'))a.rel=(a.rel+' noopener noreferrer').trim()});
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start,{once:true});else start();
})();