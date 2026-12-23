(() => {
  "use strict";
  const $ = (s, root=document) => root.querySelector(s);
  const esc = value => String(value ?? "").replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
  const params = new URLSearchParams(location.search);
  const datasetId = params.get("id") || "";
  const number = value => value == null || value === "" ? "—" : Number(value).toLocaleString(lang === "fa" ? "fa-IR" : "en-US");
  const dateText = value => {
    if (!value) return null;
    const d = new Date(value);
    if (Number.isNaN(d.getTime())) return String(value);
    return new Intl.DateTimeFormat(lang === "fa" ? "fa-IR" : "en-GB",{dateStyle:"medium",timeZone:"UTC"}).format(d);
  };
  let lang = "fa", profile = null, observationChart = null, indicatorChart = null, entityChart = null;
  const t = (en,fa) => lang === "fa" ? fa : en;
  const domainLabels = {
    "AFG-01": ["Geography & Infrastructure","جغرافیا و زیرساخت"],
    "AFG-02": ["Health, Education & Humanitarian","سلامت، آموزش و امور بشردوستانه"],
    "AFG-03": ["Agriculture, Environment & Climate","کشاورزی، محیط‌زیست و اقلیم"],
    "AFG-04": ["Languages & Artificial Intelligence","زبان‌ها و هوش مصنوعی"],
    "AFG-05": ["History, Culture, News & Sports","تاریخ، فرهنگ، رسانه و ورزش"],
    "AFG-06": ["Demographics, Economy & Finance","جمعیت، اقتصاد و امور مالی"]
  };
  const statusLabels = {
    actual:["Actual","واقعی"], estimate:["Estimate","برآورد"],
    projection:["Projection","پیش‌بینی"], modelled:["Modelled","مدل‌سازی‌شده"],
    reported:["Reported","گزارش‌شده"], preliminary:["Preliminary","مقدماتی"],
    revised:["Revised","بازنگری‌شده"], census:["Census","سرشماری"]
  };
  const verification = {
    A:["Verified","تأییدشده"], B:["Partially verified","تأیید نسبی"],
    C:["Catalogue / review","کاتالوگ / نیازمند بررسی"], X:["Restricted / excluded","محدود / حذف‌شده"]
  };
  const categoriesFa = {
    Geography:"جغرافیا", "Natural hazards":"مخاطرات طبیعی", "Natural geography":"جغرافیای طبیعی",
    Infrastructure:"زیرساخت", "Education":"آموزش", "Health":"سلامت", "Humanitarian":"امور بشردوستانه",
    Climate:"اقلیم", "Agriculture":"کشاورزی", "Macroeconomy":"اقتصاد کلان",
    Demographics:"جمعیت‌شناسی", "Demographics and economy":"جمعیت و اقتصاد",
    sports:"ورزش", "culture":"فرهنگ", "language":"زبان", "research":"پژوهش"
  };
  const labelStatus = value => statusLabels[String(value||"").toLowerCase()]?.[lang==="fa"?1:0] || value || "—";
  const labelDomain = id => domainLabels[id]?.[lang==="fa"?1:0] || id || "—";
  const showError = message => {
    $("#loading-state").hidden = true; $("#dataset-root").hidden = true;
    $("#error-state").hidden = false; $("#error-message").textContent = message;
  };
  async function getProfile() {
    if (!datasetId) throw new Error(t("No dataset ID was provided in the page URL.","شناسه دیتاست در نشانی صفحه مشخص نشده است."));
    const urls = ["data/dataset_intelligence.json","api/v1/datasets.json"];
    let lastError;
    for (const url of urls) {
      try {
        const response = await fetch(url,{cache:"no-store"});
        if (!response.ok) throw new Error(url+" returned "+response.status);
        const payload = await response.json();
        if (Array.isArray(payload.profiles)) {
          const found = payload.profiles.find(p => p.dataset?.dataset_id === datasetId);
          if (!found) throw new Error(t("Dataset ID not found in the published intelligence index.","این شناسه در نمایه هوشمندی منتشرشده پیدا نشد."));
          return {profile:found,generatedAt:payload.generated_at_utc,basis:payload};
        }
        const items = payload.data || [];
        const d = items.find(x => x.dataset_id === datasetId);
        if (d) return {profile:{dataset:d,translation:{},observation_summary:{normalized_observation_count:0,indicator_count:0,geography_count:0},sample:[],provenance:[],sources:[],files:[]},generatedAt:payload.generated_at_utc,basis:null};
      } catch (error) { lastError = error; }
    }
    throw lastError || new Error("Dataset profile not found");
  }
  function applyLanguage() {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "fa" ? "rtl" : "ltr";
    $("[data-en][data-fa]").forEach(node => { node.textContent = node.dataset[lang]; });
    $("#language-toggle").textContent = lang === "fa" ? "English" : "فارسی";
    $("#language-toggle").setAttribute("aria-label", lang === "fa" ? "تغییر زبان" : "Switch language");
    document.title = t("Dataset Intelligence | Awesome Afghanistan Datasets", "نمایهٔ داده | مجموعه‌داده‌های افغانستان");
    if (profile) renderProfile();
  }
  function $$(selector) { return [...document.querySelectorAll(selector)]; }
  function setText(id,value) { const el=$("#"+id); if(el) el.textContent = value == null || value === "" ? "—" : String(value); }
  function createMetaCell(label,value,link) {
    const safeValue = value == null || value === "" ? t("Not recorded","ثبت نشده") : value;
    return '<div class="meta-cell"><small>'+esc(label)+'</small><strong>'+(link ? '<a href="'+esc(link)+'" target="_blank" rel="noopener noreferrer">'+esc(safeValue)+'</a>' : esc(safeValue))+'</strong></div>';
  }
  function renderProfile() {
    const p=profile, d=p.dataset||{}, tr=p.translation||{}, summary=p.observation_summary||{};
    const title = lang==="fa" ? (tr.title_fa || d.title) : d.title;
    const description = lang==="fa" ? (tr.description_fa || "") : (d.description || "");
    $("#dataset-title").textContent = title || d.dataset_id;
    $("#dataset-title-fa").hidden = !(lang==="en" && tr.title_fa);
    $("#dataset-title-fa").textContent = tr.title_fa || "";
    $("#dataset-description").textContent = description || (lang==="fa"
      ? t("","شرح رسمی فارسی برای این دیتاست هنوز ثبت نشده است. عنوان اصلی، فراداده ناشر و پیوند منبع در ادامه حفظ شده‌اند.")
      : t("The catalogue does not contain a detailed English description for this entry. The publisher title and source link are retained as the authoritative reference.",""));
    $("#dataset-use").hidden = !(lang==="fa" && tr.use_fa);
    $("#dataset-use").textContent = tr.use_fa ? t("Suggested use: ","کاربرد پیشنهادی: ")+tr.use_fa : "";
    $("#translation-note").hidden = !(lang==="fa" && !tr.description_fa);
    $("#translation-note").textContent = lang==="fa" && !tr.description_fa ? t("Persian editorial description has not yet been reviewed for this entry. No automatic translation is presented as fact.","توضیح فارسی بازبینی‌شده برای این مورد هنوز ثبت نشده است؛ ترجمه خودکار به‌عنوان واقعیت نمایش داده نمی‌شود.") : "";
    setText("dataset-id",d.dataset_id);
    setText("dataset-publisher",d.publisher);
    const domain=$("#domain-chip"); domain.textContent=labelDomain(d.section_id); domain.className="chip green";
    const v=verification[d.verification_status]||["Unverified","تأییدنشده"];
    const vc=$("#verification-chip");vc.textContent=t(v[0],v[1]);vc.className="chip "+(d.verification_status==="A"?"green":d.verification_status==="X"?"red":"gold");
    const av=$("#availability-chip");
    const redistributable=Number(d.redistribution_allowed)===1;
    av.textContent=redistributable?t("Redistribution allowed in registry","بازنشر در فراداده مجاز است"):t("Redistribution not confirmed / not allowed","بازنشر تأیید نشده یا مجاز نیست");
    av.className="chip "+(redistributable?"green":"red");
    $("#category-tags").innerHTML=[
      d.category ? '<span class="chip">'+esc(lang==="fa"?(categoriesFa[d.category]||d.category):d.category)+'</span>' : "",
      d.subcategory ? '<span class="chip">'+esc(d.subcategory)+'</span>' : "",
      d.file_format ? '<span class="chip">'+esc(d.file_format)+'</span>' : "",
      d.language ? '<span class="chip">'+esc(d.language)+'</span>' : ""
    ].join("");
    const prov=(p.provenance||[]).slice().sort((a,b)=>String(b.retrieved_at_utc||"").localeCompare(String(a.retrieved_at_utc||"")));
    const retrieved=prov[0]?.retrieved_at_utc;
    const updated=d.last_updated;
    $("#freshness-label").textContent=updated
      ? t("Source update recorded: ","به‌روزرسانی منبع ثبت‌شده: ")+dateText(updated)
      : retrieved
        ? t("Last recorded retrieval: ","آخرین دریافت ثبت‌شده: ")+dateText(retrieved)
        : t("No source update / retrieval date recorded","تاریخ به‌روزرسانی یا دریافت منبع ثبت نشده است");
    setText("metric-records",number(d.record_count));
    setText("metric-observations",number(summary.normalized_observation_count||0));
    setText("metric-indicators",number(summary.indicator_count||0));
    setText("metric-geographies",number(summary.geography_count||0));
    setText("metric-entity-records",number(p.entity_record_count||0));
    renderMetadata(d);renderQuality(p);renderProvenance(p);renderLicence(p);renderGeography(p);renderAi(p);renderEntityInventory(p);renderSamples(p);renderCharts(p);
    const basis=$("#methodology-note");
    basis.textContent=lang==="fa"
      ? "تعداد رکورد کاتالوگ از فراداده منبع می‌آید؛ تعداد مشاهدات نرمال‌شده فقط ردیف‌های جدول observations را می‌شمارد. این دو عدد ممکن است متفاوت باشند. درصد کامل‌بودن فراداده فقط میزان تکمیل مستندات است و جایگزین امتیاز کیفیت داده نمی‌شود. نمونه پایین صفحه، کل دیتاست نیست."
      : "Catalogue record_count is sourced from dataset metadata; normalized_observation_count counts only rows in the central observations table. They may differ. Metadata completeness measures documentation coverage, not data quality. The sample below is not the full dataset.";
    setText("generated-at",t("Profile export: ","خروجی پروفایل: ")+(window.profileGeneratedAt?dateText(window.profileGeneratedAt):t("not available","ناموجود")));
    $("#copy-id").disabled=false;
    $("#copy-id").onclick=async()=>{try{await navigator.clipboard.writeText(d.dataset_id);$("#copy-id span").textContent=t("Copied","کپی شد")}catch{$("#copy-id span").textContent=t("Copy unavailable","کپی در دسترس نیست")}};
    $("#download-sample-csv").disabled=!(p.sample||[]).length;
    $("#download-sample-json").disabled=!(p.sample||[]).length;
    $("#download-sample-csv").onclick=()=>downloadSample("csv");
    $("#download-sample-json").onclick=()=>downloadSample("json");
  }
  function renderMetadata(d) {
    const period=d.temporal_coverage_start||d.temporal_coverage_end
      ? (d.temporal_coverage_start||"—")+" — "+(d.temporal_coverage_end||"—") : null;
    const cells=[
      [t("Geographic coverage","پوشش جغرافیایی"),d.geographic_coverage],
      [t("Temporal coverage","پوشش زمانی"),period],
      [t("Publication date","تاریخ انتشار"),dateText(d.publication_date)],
      [t("Last source update","آخرین به‌روزرسانی منبع"),dateText(d.last_updated)],
      [t("Access method","روش دسترسی"),d.access_method],
      [t("File format","قالب فایل"),d.file_format],
      [t("File size","حجم فایل"),d.file_size_bytes==null?null:formatBytes(d.file_size_bytes)],
      [t("Column count","تعداد ستون‌ها"),d.column_count==null?null:number(d.column_count)],
      [t("Dataset language","زبان داده"),d.language],
      [t("Country / ISO3","کشور / کد ISO3"),d.country_iso3],
      [t("Technical validation","اعتبارسنجی فنی"),d.technical_validation],
      [t("Quality score in catalogue","امتیاز کیفیت در کاتالوگ"),d.quality_score==null?null:d.quality_score+" / 5"],
      [t("Content SHA-256","هش SHA-256 محتوا"),d.sha256 ? d.sha256.slice(0,18)+"…" : null],
      [t("Parent dataset","دیتاست والد"),d.parent_dataset_id]
    ];
    $("#metadata-grid").innerHTML=cells.map(([k,v])=>createMetaCell(k,v)).join("");
  }
  function formatBytes(n){if(n==null)return "—";const units=["B","KB","MB","GB"];let v=Number(n),i=0;while(v>=1024&&i<units.length-1){v/=1024;i++}return v.toFixed(i?1:0)+" "+units[i]}
  function renderQuality(p) {
    const q=p.quality_check, completeness=p.metadata_completeness_percent;
    let html="";
    if(q){
      const overall=q.overall_score==null?null:Number(q.overall_score);
      const passed=q.passed==null?null:Number(q.passed)===1;
      html+='<div class="quality-summary"><div class="quality-head"><div><div class="section-kicker">'+esc(t("LATEST STORED CHECK","آخرین بررسی ثبت‌شده"))+'</div><div class="quality-score">'+(overall==null?"—":overall.toFixed(2))+' <small>/ 5</small></div></div><span class="quality-status">'+esc(passed===null?t("Result not recorded","نتیجه ثبت نشده"):passed?t("Passed","موفق"):t("Needs review","نیازمند بازبینی"))+'</span></div><div class="quality-foot">'+esc(t("Check timestamp: ","زمان بررسی: ")+(dateText(q.check_timestamp_utc)||"—"))+'</div></div>';
      const metrics=[
        ["Completeness","کامل‌بودن","completeness_score"],["Accuracy","دقت","accuracy_score"],
        ["Consistency","سازگاری","consistency_score"],["Validity","اعتبار","validity_score"],
        ["Uniqueness","یکتایی","uniqueness_score"],["Timeliness","به‌هنگامی","timeliness_score"],
        ["Geographic coverage","پوشش جغرافیایی","geographic_coverage_score"],["Temporal coverage","پوشش زمانی","temporal_coverage_score"],
        ["Licensing clarity","شفافیت مجوز","licensing_clarity_score"],["Provenance","مستندسازی منشأ","provenance_score"]
      ].filter(([,,key])=>q[key]!=null);
      html+='<div class="score-grid">'+metrics.map(([en,fa,key])=>{const n=Math.max(0,Math.min(5,Number(q[key])));return '<div class="score-item"><label><span>'+esc(t(en,fa))+'</span><b>'+n.toFixed(1)+'/5</b></label><div class="score-track"><div class="score-fill" style="width:'+(n/5*100)+'%"></div></div></div>'}).join("")+'</div>';
      if(q.check_notes) html+='<p class="quality-foot">'+esc(q.check_notes)+'</p>';
    }else{
      html+='<div class="quality-summary"><div class="quality-head"><b>'+esc(t("No stored quality-check result","نتیجه بررسی کیفیت ثبت نشده است"))+'</b><span class="quality-status">'+esc(t("Not assessed here","در این بخش ارزیابی نشده"))+'</span></div><p class="quality-foot">'+esc(t("The database contains no latest data_quality_checks row for this dataset. A score is not inferred from the verification letter or metadata coverage.","برای این دیتاست ردیفی در جدول data_quality_checks موجود نیست. از حرف اعتبارسنجی یا تکمیل فراداده، امتیاز کیفیت حدس زده نمی‌شود."))+'</p></div>';
    }
    if(completeness!=null){
      html+='<div class="completeness"><div class="completeness-line"><span>'+esc(t("Metadata completeness","کامل‌بودن فراداده"))+'</span><strong>'+Number(completeness).toFixed(1)+'%</strong></div><div class="score-track" style="margin-top:9px"><div class="score-fill" style="width:'+Math.max(0,Math.min(100,Number(completeness)))+'%;background:linear-gradient(90deg,#397bd5,#93c5fd)"></div></div><div class="quality-foot">'+esc(t("Calculated from the presence of 11 documentation fields. It is not a quality score.","محاسبه‌شده از وجود ۱۱ فیلد مستندسازی؛ این عدد امتیاز کیفیت داده نیست."))+'</div></div>';
    }
    $("#quality-content").innerHTML=html;
  }
  function renderProvenance(p) {
    const sources=p.sources||[], provenance=p.provenance||[];
    let html="";
    sources.forEach(s=>{
      html+='<div class="stack-item"><div class="stack-item-head"><b>'+esc(s.title||s.publisher||s.source_id)+'</b><small>'+esc(s.relationship_role||"")+'</small></div><p>'+esc([s.publisher,s.source_type,s.reference_period].filter(Boolean).join(" · ")||t("Source registry entry","رکورد فهرست منابع"))+'</p>'+(s.url?'<a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.url)+' ↗</a>':"")+(s.quality_note?'<p>'+esc(s.quality_note)+'</p>':"")+'</div>';
    });
    provenance.forEach((v,i)=>{
      html+='<div class="stack-item"><div class="stack-item-head"><b>'+esc(v.extraction_method||t("Retrieval record","رکورد دریافت"))+'</b><small>'+esc(dateText(v.retrieved_at_utc)||"—")+'</small></div><p>'+esc(v.transformation_notes||t("No transformation note recorded.","یادداشت پردازش ثبت نشده است."))+'</p>'+(v.retrieval_url?'<a href="'+esc(v.retrieval_url)+'" target="_blank" rel="noopener noreferrer">'+esc(v.retrieval_url)+' ↗</a>':"")+(v.lineage_parent_dataset_id?'<p>'+esc(t("Parent dataset: ","دیتاست والد: ")+v.lineage_parent_dataset_id)+'</p>':"")+'</div>';
    });
    if(!html) html='<div class="empty-note">'+esc(t("No linked source or provenance records are stored for this dataset.","برای این دیتاست منبع یا منشأ داده‌ای در پایگاه ثبت نشده است."))+'</div>';
    $("#provenance-content").innerHTML=html;
  }
  function renderLicence(p) {
    const d=p.dataset||{},redistributable=Number(d.redistribution_allowed)===1;
    $("#licence-content").innerHTML='<div class="licence-box"><b>'+esc(d.license||d.license_id||t("Licence not recorded","مجوز ثبت نشده"))+'</b><p>'+esc(d.license_id||t("No SPDX / registry identifier supplied","شناسه SPDX یا فهرست مجوز ارائه نشده است"))+'</p><div class="licence-warning">'+esc(redistributable?t("The project registry marks redistribution as allowed. The upstream licence and attribution requirements still apply.","در فهرست پروژه بازنشر مجاز ثبت شده است؛ رعایت متن مجوز اصلی و الزام انتساب همچنان ضروری است."):t("The registry does not confirm redistribution permission. The page will not expose repository file downloads for this record; use the upstream source and check its terms.","مجوز بازنشر در فهرست پروژه تأیید نشده است. دانلود فایل مخزن برای این مورد فعال نمی‌شود؛ شرایط منبع اصلی را بررسی کنید."))+'</div></div>';
    const files=p.files||[];
    let fileHtml=files.length?files.map(f=>'<div class="file-row"><div><b>'+esc(f.filename||f.relative_path)+'</b><small>'+esc([f.file_role,f.file_format,formatBytes(f.file_size_bytes),f.record_count!=null?number(f.record_count)+" records":""].filter(Boolean).join(" · "))+'</small></div>'+(f.download_url?'<a href="'+esc(f.download_url)+'" download>'+esc(t("Download","دانلود"))+' ↗</a>':'<span class="disabled-file">'+esc(t("Download restricted","دانلود محدود"))+'</span>')+'</div>').join(""):'<div class="empty-note">'+esc(t("No linked repository files are recorded for this dataset.","فایل پیوندخورده‌ای برای این دیتاست در فهرست فایل‌ها ثبت نشده است."))+'</div>';
    $("#files-content").innerHTML=fileHtml;
  }
  function renderGeography(p) {
    const items=p.geography_breakdown||[];
    if(!items.length){
      $("#geography-content").innerHTML='<div class="empty-note">'+esc(t("No linked geography breakdown is available in normalized observations.","تفکیک جغرافیایی در جدول مشاهدات نرمال‌شده موجود نیست."))+'</div>';
      return;
    }
    const max=Math.max(...items.map(x=>Number(x.records)||0),1);
    const rows=items.slice(0,10).map(g=>{
      const name=[g.name_local,g.name_en].filter(Boolean).join(" · ")||g.geography_level||"—";
      const width=Math.max(0,Math.min(100,(Number(g.records)||0)/max*100));
      return '<div class="geo-row"><span class="geo-name">'+esc(name)+' <small style="color:#8190a3">('+esc(g.geography_level||"") +')</small></span><b class="geo-count">'+esc(number(g.records))+'</b><div class="geo-track"><span style="width:'+width+'%"></span></div></div>';
    }).join("");
    $("#geography-content").innerHTML='<div class="geo-list">'+rows+'</div>';
  }
  function renderEntityInventory(p) {
    const items = (p.entity_table_counts || [])
      .filter(item => Number(item.record_count) > 0)
      .slice()
      .sort((a,b) => Number(b.record_count) - Number(a.record_count));
    const total = Number(p.entity_record_count || 0);
    setText("entity-table-count", t(items.length + " linked tables", items.length.toLocaleString("fa-IR") + " جدول متصل"));
    const canvas = $("#entity-chart");
    const empty = $("#entity-empty");
    const list = $("#entity-list");
    if (entityChart) {
      entityChart.destroy();
      entityChart = null;
    }
    if (!items.length) {
      canvas.hidden = true;
      empty.hidden = false;
      list.replaceChildren();
      return;
    }
    canvas.hidden = false;
    empty.hidden = true;
    if (window.Chart) {
      const shown = items.slice(0, 10).reverse();
      entityChart = new Chart(canvas, {
        type: "bar",
        data: {
          labels: shown.map(item => item.table),
          datasets: [{
            label: t("Dedicated table rows","ردیف‌های جداول تخصصی"),
            data: shown.map(item => Number(item.record_count) || 0),
            backgroundColor: "rgba(96,165,250,.72)",
            borderColor: "#60a5fa",
            borderWidth: 1,
            borderRadius: 6
          }]
        },
        options: {
          indexAxis: "y",
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: { callbacks: { label: c => number(c.parsed.x) + " " + t("records","رکورد") } }
          },
          scales: {
            x: { beginAtZero: true, ticks: { color: "#93a4b8", precision: 0 }, grid: { color: "rgba(255,255,255,.06)" } },
            y: { ticks: { color: "#c1cedc", font: { size: 10 } }, grid: { display: false } }
          }
        }
      });
    }
    list.replaceChildren();
    items.forEach(item => {
      const row = document.createElement("div");
      row.className = "entity-item";
      const left = document.createElement("div");
      const name = document.createElement("b");
      name.textContent = item.table;
      const note = document.createElement("small");
      note.textContent = item.linkage_basis === "dataset_id foreign-key column"
        ? t("Linked through the dataset_id field","پیوند از طریق فیلد dataset_id")
        : t("Explicit repository source-to-table mapping","نگاشت صریح منبع به جدول در مخزن");
      left.append(name,note);
      const count = document.createElement("strong");
      count.textContent = number(item.record_count);
      row.append(left,count);
      list.append(row);
    });
    if (total > 0 && !items.length) empty.hidden = false;
  }
  function renderAi(p) {
    const a=p.ai_readiness;
    if(!a){$("#ai-content").innerHTML='<div class="empty-note">'+esc(t("No AI-readiness assessment is stored for this dataset.","ارزیابی آمادگی هوش مصنوعی برای این دیتاست ثبت نشده است."))+'</div>';return}
    const flags=[
      ["Training","آموزش","training_suitable"],["Evaluation","ارزیابی","evaluation_suitable"],
      ["Retrieval","بازیابی","retrieval_suitable"],["Statistical analysis","تحلیل آماری","statistical_analysis_suitable"],
      ["Not suitable for ML","نامناسب برای ML","not_suitable_for_ml"]
    ];
    $("#ai-content").innerHTML='<div class="ai-grid">'+flags.map(([en,fa,key])=>{const yes=Number(a[key])===1;return '<div class="ai-flag '+(yes?"":"no")+'"><span>'+esc(t(en,fa))+'</span><i class="fa-solid '+(yes?"fa-circle-check":"fa-circle-minus")+'"></i></div>'}).join("")+'</div><div class="ai-meta">'+esc(t("Modality: ","نوع داده: ")+(a.modality||"—"))+'<br>'+esc(t("Languages: ","زبان‌ها: ")+(a.language_codes||"—"))+'<br>'+esc(t("Dialect provenance: ","منشأ گویشی: ")+(a.dialect_provenance||"—"))+'<br>'+esc(t("Deduplication: ","حذف تکرار: ")+(a.deduplication_status||"—"))+'<br>'+esc(t("Privacy review: ","بازبینی حریم خصوصی: ")+(a.privacy_review_status||"—"))+'<br>'+esc(t("Consent: ","رضایت: ")+(a.consent_status||"—"))+(a.notes?'<br>'+esc(a.notes):"")+'</div>';
  }
  function renderCharts(p) {
    const timeline=p.time_distribution||[], indicators=p.indicator_breakdown||[];
    if(observationChart){observationChart.destroy();observationChart=null}
    if(indicatorChart){indicatorChart.destroy();indicatorChart=null}
    const canvas=$("#observation-chart");
    if(timeline.length&&window.Chart){
      const years=[...new Set(timeline.map(x=>Number(x.year)))].sort((a,b)=>a-b);
      const statuses=[...new Set(timeline.map(x=>x.status||"reported"))];
      const dataByStatus=statuses.map((status,i)=>({label:labelStatus(status),data:years.map(y=>timeline.filter(x=>Number(x.year)===y&&x.status===status).reduce((sum,x)=>sum+Number(x.records||0),0)),backgroundColor:["#34d399","#60a5fa","#e7be68","#b99af8","#fb7185","#94a3b8"][i%6],borderColor:["#34d399","#60a5fa","#e7be68","#b99af8","#fb7185","#94a3b8"][i%6],borderWidth:2,tension:.28,pointRadius:2,fill:false}));
      observationChart=new Chart(canvas,{type:"line",data:{labels:years,datasets:dataByStatus},options:{responsive:true,maintainAspectRatio:false,interaction:{mode:"index",intersect:false},plugins:{legend:{position:"bottom",labels:{color:"#b8c6d6",usePointStyle:true,boxWidth:7,font:{size:10}}},tooltip:{callbacks:{label:c=>c.dataset.label+": "+number(c.parsed.y)}}},scales:{x:{ticks:{color:"#93a4b8",maxTicksLimit:12},grid:{color:"rgba(255,255,255,.045)"}},y:{beginAtZero:true,ticks:{color:"#93a4b8",precision:0},grid:{color:"rgba(255,255,255,.06)"}}}}});
      $("#time-empty").hidden=true;setText("year-range",years[0]+" — "+years[years.length-1]);
    }else{$("#observation-chart").hidden=true;$("#time-empty").hidden=false;setText("year-range","—")}
    if(indicators.length&&window.Chart){
      const rows=indicators.slice(0,8).reverse();
      indicatorChart=new Chart($("#indicator-chart"),{type:"bar",data:{labels:rows.map(x=>x.indicator_code||x.indicator_name),datasets:[{label:t("Records","رکوردها"),data:rows.map(x=>Number(x.records)||0),backgroundColor:"rgba(52,211,153,.72)",borderColor:"#34d399",borderWidth:1,borderRadius:6}]},options:{indexAxis:"y",responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{callbacks:{label:c=>number(c.parsed.x)+" "+t("records","رکورد")}}},scales:{x:{beginAtZero:true,ticks:{color:"#93a4b8",precision:0},grid:{color:"rgba(255,255,255,.06)"}},y:{ticks:{color:"#c1cedc",font:{size:9}},grid:{display:false}}}}});
      $("#indicator-empty").hidden=true;
    }else{$("#indicator-chart").hidden=true;$("#indicator-empty").hidden=false}
  }
  function renderSamples(p) {
    const rows=p.sample||[];
    $("#sample-count").textContent=rows.length?t("Showing "+rows.length+" preview rows. Values, units and status fields are preserved from the database.","نمایش "+number(rows.length)+" ردیف نمونه؛ مقدار، واحد و وضعیت مطابق پایگاه داده حفظ شده‌اند."):"";
    $("#sample-empty").hidden=!!rows.length;
    $("#sample-head").innerHTML=rows.length?'<tr>'+[
      t("Indicator","شاخص"),t("Geography","جغرافیا"),t("Year / period","سال / دوره"),
      t("Value","مقدار"),t("Unit","واحد"),t("Status","وضعیت"),t("Derived","مشتق‌شده")
    ].map(x=>'<th>'+esc(x)+'</th>').join("")+'</tr>':"";
    $("#sample-body").innerHTML=rows.map(r=>'<tr><td>'+esc(r.indicator_name||r.indicator_code||"—")+'</td><td>'+esc([r.geography_local,r.geography_name].filter(Boolean).join(" · ")||"—")+'</td><td>'+esc(r.year||r.period_label||"—")+'</td><td class="numeric">'+esc(r.value_numeric??r.value_text??"—")+'</td><td>'+esc(r.unit||"—")+'</td><td><span class="status-tag">'+esc(labelStatus(r.observation_status))+'</span></td><td>'+esc(r.is_derived? t("Yes","بله"):t("No","خیر"))+'</td></tr>').join("");
  }
  function downloadSample(format) {
    const rows=profile.sample||[];if(!rows.length)return;
    const d=profile.dataset||{},name=String(d.dataset_id||"dataset").replace(/[^a-zA-Z0-9._-]/g,"_");
    let blob,filename;
    if(format==="json"){
      blob=new Blob([JSON.stringify({dataset_id:d.dataset_id,description:t("A preview sample only; not the complete source dataset.","فقط نمونه پیش‌نمایش؛ نه کل دیتاست منبع."),count:rows.length,data:rows},null,2)],{type:"application/json;charset=utf-8"});
      filename=name+"_sample.json";
    }else{
      const cols=Object.keys(rows[0]);
      const cell=v=>'"'+String(v??"").replace(/"/g,'""')+'"';
      const csv="\uFEFF"+[cols.map(cell).join(","),...rows.map(row=>cols.map(c=>cell(row[c])).join(","))].join("\r\n");
      blob=new Blob([csv],{type:"text/csv;charset=utf-8"});filename=name+"_sample.csv";
    }
    const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download=filename;document.body.append(a);a.click();a.remove();URL.revokeObjectURL(url);
  }
  async function init(){
    try{
      const result=await getProfile();profile=result.profile;window.profileGeneratedAt=result.generatedAt;
      $("#loading-state").hidden=true;$("#dataset-root").hidden=false;
      renderProfile();
    }catch(error){showError(error.message||t("Could not load this dataset profile.","بارگذاری پروفایل این دیتاست ناموفق بود."))}
  }
  $("#language-toggle").addEventListener("click",()=>{lang=lang==="en"?"fa":"en";applyLanguage()});
  applyLanguage();
  init();
})();