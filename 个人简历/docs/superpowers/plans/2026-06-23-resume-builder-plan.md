# Resume Builder Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a single-file resume builder with two templates, real-time preview, and PDF export.

**Architecture:** Single `index.html` with embedded CSS and vanilla JS. Two-column layout (edit + preview). Data stored in a JS object, synced to localStorage. Two template render functions. html2pdf.js via CDN for PDF export.

**Tech Stack:** HTML5, CSS3, vanilla JavaScript, html2pdf.js 0.10.1 (CDN)

## Global Constraints

- Single file: `index.html`, no build step
- html2pdf.js loaded from cdnjs CDN, with window.print() fallback
- localStorage key: `resume-builder-data`
- Two templates: `zh` (Chinese, serif) and `en` (English, sans-serif)
- Empty fields hidden in preview, not shown as blank labels

---

### Task 1: HTML Skeleton + Layout CSS

**Files:**
- Create: `index.html`

**Interfaces:**
- Produces: Two-column layout with `.edit-panel` (40%) and `.preview-panel` (60%), preview card with A4 aspect ratio placeholder

- [ ] **Step 1: Write the HTML skeleton**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>简历制作</title>
<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --edit-width: 40%;
  --preview-width: 60%;
  --bg: #f0f2f5;
  --panel-bg: #fff;
  --text: #333;
  --text-light: #666;
  --border: #e0e0e0;
  --primary: #1a73e8;
  --radius: 8px;
  --shadow: 0 2px 12px rgba(0,0,0,0.08);
}

body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  background: var(--bg);
  color: var(--text);
  height: 100vh;
  overflow: hidden;
}

.app {
  display: flex;
  height: 100vh;
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
  gap: 20px;
}

.edit-panel {
  width: var(--edit-width);
  min-width: 360px;
  background: var(--panel-bg);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  overflow-y: auto;
  padding: 24px;
}

.preview-panel {
  width: var(--preview-width);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.preview-card {
  width: 210mm;
  min-height: 297mm;
  background: #fff;
  box-shadow: var(--shadow);
  padding: 25mm 20mm;
  font-size: 14px;
  line-height: 1.6;
  transform-origin: top center;
  flex-shrink: 0;
}

.preview-wrapper {
  flex: 1;
  overflow-y: auto;
  display: flex;
  justify-content: center;
  padding: 10px 0;
  width: 100%;
}
</style>
</head>
<body>
<div class="app">
  <div class="edit-panel">
    <h2 style="margin-bottom:16px;">简历编辑</h2>
    <p style="color:var(--text-light);">表单区域（后续任务添加）</p>
  </div>
  <div class="preview-panel">
    <div class="preview-wrapper">
      <div class="preview-card">
        <p style="color:#999; text-align:center;">预览区域</p>
      </div>
    </div>
    <button style="padding:12px 32px; background:var(--primary); color:#fff; border:none; border-radius:6px; font-size:16px; cursor:pointer;">导出 PDF</button>
  </div>
</div>
<script>
// JS will be added in subsequent tasks
</script>
</body>
</html>
```

- [ ] **Step 2: Open index.html in browser and verify layout**

Run: Open `index.html` in browser
Expected: Two-column layout visible, edit panel on left, preview card on right, export button at bottom

- [ ] **Step 3: Commit**

---

### Task 2: Data Model + Simple Form + Basic Preview

**Files:**
- Modify: `index.html`

**Interfaces:**
- Produces: `data` object, `initForm()` function, `updatePreview()` function
- Consumes: HTML skeleton from Task 1

- [ ] **Step 1: Replace `<script>` block with data model and form rendering**

Replace the empty `<script>...</script>` with:

```html
<script>
const DEFAULT_DATA = {
  template: 'zh',
  basic: { name: '张三', title: '前端工程师', email: 'zhangsan@example.com', phone: '138-0000-0000', location: '上海', website: '' },
  summary: '拥有5年前端开发经验，擅长React和TypeScript，曾主导多个大型项目的架构设计与开发。',
  experience: [
    { company: '某科技有限公司', title: '高级前端工程师', start: '2021-03', end: '', description: '负责核心产品前端架构设计\n主导A/B/C三个重点项目的前端开发\n推动团队技术升级，引入TypeScript' }
  ],
  education: [
    { school: 'XX大学', major: '计算机科学与技术', degree: '本科', start: '2014-09', end: '2018-06' }
  ],
  skills: 'JavaScript, TypeScript, React, Vue, Node.js, CSS3, Git, Webpack',
  projects: [
    { name: '电商平台重构', description: '将原有jQuery项目重构为React技术栈，性能提升60%', tech: 'React, TypeScript, Redux', url: '' }
  ]
};

let data = JSON.parse(JSON.stringify(DEFAULT_DATA));

// Render functions will be added in Task 4
function updatePreview() {
  document.querySelector('.preview-card').innerHTML = '<p style="color:#999;text-align:center;">预览待实现</p>';
}

function saveData() {
  localStorage.setItem('resume-builder-data', JSON.stringify(data));
}

// --- Form Field Helpers ---
function field(label, value, onChange) {
  return `<label style="display:block;margin-bottom:12px;">
    <span style="display:block;font-size:13px;color:var(--text-light);margin-bottom:4px;">${label}</span>
    <input type="text" value="${escapeHtml(value)}" oninput="handleInput(this, '${onChange}')" style="width:100%;padding:8px 12px;border:1px solid var(--border);border-radius:4px;font-size:14px;">
  </label>`;
}

function textarea(label, value, onChange) {
  return `<label style="display:block;margin-bottom:12px;">
    <span style="display:block;font-size:13px;color:var(--text-light);margin-bottom:4px;">${label}</span>
    <textarea rows="3" oninput="handleInput(this, '${onChange}')" style="width:100%;padding:8px 12px;border:1px solid var(--border);border-radius:4px;font-size:14px;resize:vertical;">${escapeHtml(value)}</textarea>
  </label>`;
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function handleInput(el, path) {
  const keys = path.split('.');
  let obj = data;
  for (let i = 0; i < keys.length - 1; i++) obj = obj[keys[i]];
  obj[keys[keys.length - 1]] = el.value;
  updatePreview();
  debouncedSave();
}

let saveTimer;
function debouncedSave() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(saveData, 500);
}

// --- Form Rendering ---
function renderForm() {
  const basic = data.basic;
  const html = `
    <h2 style="margin-bottom:16px;">简历编辑</h2>
    <div style="margin-bottom:16px;">
      <button onclick="switchTemplate('zh')" style="padding:6px 16px;border:1px solid var(--border);border-radius:4px 0 0 4px;background:${data.template==='zh'?'var(--primary)':'#fff'};color:${data.template==='zh'?'#fff':'var(--text)'};cursor:pointer;">中文模板</button>
      <button onclick="switchTemplate('en')" style="padding:6px 16px;border:1px solid var(--border);border-radius:0 4px 4px 0;background:${data.template==='en'?'var(--primary)':'#fff'};color:${data.template==='en'?'#fff':'var(--text)'};cursor:pointer;">English</button>
    </div>
    <section class="form-section">
      <h3>基本信息</h3>
      <div class="section-content">
        ${field('姓名 / Name', basic.name, 'basic.name')}
        ${field('职位 / Title', basic.title, 'basic.title')}
        ${field('邮箱 / Email', basic.email, 'basic.email')}
        ${field('电话 / Phone', basic.phone, 'basic.phone')}
        ${field('城市 / Location', basic.location, 'basic.location')}
        ${field('网站 / Website', basic.website, 'basic.website')}
      </div>
    </section>
    <section class="form-section">
      <h3>个人简介 / Summary</h3>
      <div class="section-content">
        ${textarea('', data.summary, 'summary')}
      </div>
    </section>
    <p style="color:var(--text-light);margin-top:16px;">更多模块将在后续任务添加...</p>
  `;
  document.querySelector('.edit-panel').innerHTML = html;
}

// Placeholder for template switching
function switchTemplate(tpl) {
  data.template = tpl;
  renderForm();
  updatePreview();
  debouncedSave();
}

// Init
function loadData() {
  const saved = localStorage.getItem('resume-builder-data');
  if (saved) {
    try { data = JSON.parse(saved); } catch(e) { data = JSON.parse(JSON.stringify(DEFAULT_DATA)); }
  }
}

loadData();
renderForm();
updatePreview();
</script>
```

- [ ] **Step 2: Add form section CSS**

Add these styles after the existing CSS in `<style>`:

```css
.form-section {
  margin-bottom: 8px;
  border: 1px solid var(--border);
  border-radius: 6px;
  overflow: hidden;
}

.form-section h3 {
  padding: 12px 16px;
  background: #fafafa;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  user-select: none;
}

.form-section h3::before {
  content: '▾ ';
  font-size: 10px;
}

.form-section .section-content {
  padding: 16px;
}
```

- [ ] **Step 3: Open in browser and verify**

Expected: Form with basic info and summary fields, typing updates data (check console), template buttons toggle state

- [ ] **Step 4: Commit**

---

### Task 3: Array Sections (Experience, Education, Projects)

**Files:**
- Modify: `index.html`

**Interfaces:**
- Produces: `renderArraySection()` helper, add/delete item handlers
- Consumes: Form rendering from Task 2, `data` from Task 2

- [ ] **Step 1: Add array section rendering functions and handlers**

Replace the `// Placeholder for template switching` comment and everything after it through the end of `<script>` with:

```javascript
function switchTemplate(tpl) {
  data.template = tpl;
  renderForm();
  updatePreview();
  debouncedSave();
}

// --- Array Section Helpers ---
function arraySection(title, items, prefix, fields) {
  let html = `<section class="form-section"><h3>${title}</h3><div class="section-content">`;
  items.forEach((item, i) => {
    html += `<div class="array-item" style="border:1px solid var(--border);border-radius:4px;padding:12px;margin-bottom:8px;position:relative;">`;
    if (items.length > 1) {
      html += `<button onclick="removeItem('${prefix}',${i})" style="position:absolute;top:8px;right:8px;background:none;border:none;cursor:pointer;color:#999;font-size:18px;" title="删除">&times;</button>`;
    }
    fields.forEach(f => {
      if (f.type === 'textarea') {
        html += textarea(f.label, item[f.key] || '', `${prefix}.${i}.${f.key}`);
      } else {
        html += field(f.label, item[f.key] || '', `${prefix}.${i}.${f.key}`);
      }
    });
    html += '</div>';
  });
  html += `<button onclick="addItem('${prefix}')" style="padding:6px 12px;background:#f0f2f5;border:1px dashed var(--border);border-radius:4px;cursor:pointer;width:100%;font-size:13px;color:var(--text-light);">+ 添加</button>`;
  html += '</div></section>';
  return html;
}

function addItem(prefix) {
  const keys = prefix.split('.');
  let obj = data;
  for (const k of keys) obj = obj[k];
  if (obj.length > 0) {
    obj.push(JSON.parse(JSON.stringify(obj[0])));
    // Clear values for new item
    const last = obj[obj.length - 1];
    for (const k of Object.keys(last)) last[k] = '';
  }
  renderForm();
  updatePreview();
  debouncedSave();
}

function removeItem(prefix, index) {
  const keys = prefix.split('.');
  let obj = data;
  for (const k of keys) obj = obj[k];
  obj.splice(index, 1);
  renderForm();
  updatePreview();
  debouncedSave();
}

// --- Complete Form Rendering ---
function renderForm() {
  const basic = data.basic;
  const html = `
    <h2 style="margin-bottom:16px;">简历编辑</h2>
    <div style="margin-bottom:16px;">
      <button onclick="switchTemplate('zh')" style="padding:6px 16px;border:1px solid var(--border);border-radius:4px 0 0 4px;background:${data.template==='zh'?'var(--primary)':'#fff'};color:${data.template==='zh'?'#fff':'var(--text)'};cursor:pointer;">中文模板</button>
      <button onclick="switchTemplate('en')" style="padding:6px 16px;border:1px solid var(--border);border-radius:0 4px 4px 0;background:${data.template==='en'?'var(--primary)':'#fff'};color:${data.template==='en'?'#fff':'var(--text)'};cursor:pointer;">English</button>
    </div>
    <section class="form-section">
      <h3>基本信息 / Basic Info</h3>
      <div class="section-content">
        ${field('姓名 / Name', basic.name, 'basic.name')}
        ${field('职位 / Title', basic.title, 'basic.title')}
        ${field('邮箱 / Email', basic.email, 'basic.email')}
        ${field('电话 / Phone', basic.phone, 'basic.phone')}
        ${field('城市 / Location', basic.location, 'basic.location')}
        ${field('网站 / Website', basic.website, 'basic.website')}
      </div>
    </section>
    <section class="form-section">
      <h3>个人简介 / Summary</h3>
      <div class="section-content">
        ${textarea('', data.summary, 'summary')}
      </div>
    </section>
    ${arraySection('工作经历 / Experience', data.experience, 'experience', [
      { key: 'company', label: '公司 / Company', type: 'text' },
      { key: 'title', label: '职位 / Title', type: 'text' },
      { key: 'start', label: '开始时间 / Start (e.g. 2021-03)', type: 'text' },
      { key: 'end', label: '结束时间 / End (留空=至今)', type: 'text' },
      { key: 'description', label: '工作描述 / Description (一行一个要点)', type: 'textarea' }
    ])}
    ${arraySection('教育背景 / Education', data.education, 'education', [
      { key: 'school', label: '学校 / School', type: 'text' },
      { key: 'major', label: '专业 / Major', type: 'text' },
      { key: 'degree', label: '学历 / Degree', type: 'text' },
      { key: 'start', label: '开始时间 / Start', type: 'text' },
      { key: 'end', label: '结束时间 / End', type: 'text' }
    ])}
    <section class="form-section">
      <h3>技能 / Skills</h3>
      <div class="section-content">
        ${textarea('技能标签，用逗号或空格分隔', data.skills, 'skills')}
      </div>
    </section>
    ${arraySection('项目经验 / Projects', data.projects, 'projects', [
      { key: 'name', label: '项目名称 / Name', type: 'text' },
      { key: 'description', label: '项目描述 / Description', type: 'textarea' },
      { key: 'tech', label: '技术栈 / Tech Stack', type: 'text' },
      { key: 'url', label: '链接 / URL', type: 'text' }
    ])}
  `;
  document.querySelector('.edit-panel').innerHTML = html;
}

// Init
function loadData() {
  const saved = localStorage.getItem('resume-builder-data');
  if (saved) {
    try { data = JSON.parse(saved); } catch(e) { data = JSON.parse(JSON.stringify(DEFAULT_DATA)); }
  }
}

loadData();
renderForm();
updatePreview();
</script>
```

- [ ] **Step 2: Open in browser and verify**

Expected: All form sections visible, add/delete buttons work for array sections, data updates on input

- [ ] **Step 3: Commit**

---

### Task 4: Preview Rendering (Both Templates)

**Files:**
- Modify: `index.html`

**Interfaces:**
- Consumes: `data` object from Task 2
- Produces: `renderZh(data)` and `renderEn(data)` functions, updated `updatePreview()`

- [ ] **Step 1: Replace `updatePreview` and add template render functions**

Replace the existing `updatePreview()` function with:

```javascript
function updatePreview() {
  const html = data.template === 'zh' ? renderZh(data) : renderEn(data);
  document.querySelector('.preview-card').innerHTML = html;
}

// --- Label Maps ---
const ZH = {
  summary: '个人简介',
  experience: '工作经历',
  education: '教育背景',
  skills: '技能',
  projects: '项目经验',
  present: '至今'
};

const EN = {
  summary: 'SUMMARY',
  experience: 'EXPERIENCE',
  education: 'EDUCATION',
  skills: 'SKILLS',
  projects: 'PROJECTS',
  present: 'Present'
};

function sectionTitle(text) {
  return `<div style="border-bottom:2px solid #333;margin-bottom:10px;padding-bottom:4px;"><span style="font-weight:700;font-size:15px;">${text}</span></div>`;
}

function sectionTitleEn(text) {
  return `<div style="border-bottom:2px solid #1a73e8;margin-bottom:10px;padding-bottom:4px;"><span style="font-weight:700;font-size:14px;color:#1a73e8;letter-spacing:1px;">${text}</span></div>`;
}

function renderZh(d) {
  const b = d.basic;
  let h = '';

  // Header
  h += `<div style="text-align:center;margin-bottom:20px;">`;
  h += `<h1 style="font-size:26px;font-weight:700;margin-bottom:4px;letter-spacing:2px;">${escapeHtml(b.name)||'姓名'}</h1>`;
  const subtitle = [b.title, b.location].filter(Boolean).join(' | ');
  if (subtitle) h += `<p style="font-size:14px;color:#555;">${escapeHtml(subtitle)}</p>`;
  const contact = [b.email, b.phone, b.website].filter(Boolean).join('  |  ');
  if (contact) h += `<p style="font-size:12px;color:#777;margin-top:4px;">${escapeHtml(contact)}</p>`;
  h += `</div>`;

  // Summary
  if (d.summary.trim()) {
    h += sectionTitle(ZH.summary);
    h += `<p style="margin-bottom:14px;font-size:14px;line-height:1.7;">${escapeHtml(d.summary).replace(/\n/g,'<br>')}</p>`;
  }

  // Experience
  const exps = d.experience.filter(e => e.company || e.title);
  if (exps.length) {
    h += sectionTitle(ZH.experience);
    exps.forEach(e => {
      const dates = e.start ? `${e.start} — ${e.end || ZH.present}` : '';
      h += `<div style="margin-bottom:12px;">`;
      h += `<div style="display:flex;justify-content:space-between;align-items:baseline;">`;
      h += `<span style="font-weight:600;">${escapeHtml(e.company)}</span>`;
      h += `<span style="font-size:12px;color:#777;">${dates}</span>`;
      h += `</div>`;
      if (e.title) h += `<p style="font-size:13px;color:#555;">${escapeHtml(e.title)}</p>`;
      if (e.description.trim()) {
        const bullets = e.description.split('\n').filter(Boolean);
        h += `<ul style="margin:4px 0 0 18px;font-size:13px;">`;
        bullets.forEach(b => { h += `<li>${escapeHtml(b)}</li>`; });
        h += `</ul>`;
      }
      h += `</div>`;
    });
  }

  // Education
  const edus = d.education.filter(e => e.school);
  if (edus.length) {
    h += sectionTitle(ZH.education);
    edus.forEach(e => {
      const dates = e.start ? `${e.start} — ${e.end}` : '';
      h += `<div style="margin-bottom:8px;">`;
      h += `<div style="display:flex;justify-content:space-between;">`;
      h += `<span style="font-weight:600;">${escapeHtml(e.school)}</span>`;
      h += `<span style="font-size:12px;color:#777;">${dates}</span>`;
      h += `</div>`;
      if (e.major || e.degree) h += `<p style="font-size:13px;color:#555;">${escapeHtml([e.major,e.degree].filter(Boolean).join(' · '))}</p>`;
      h += `</div>`;
    });
  }

  // Skills
  if (d.skills.trim()) {
    h += sectionTitle(ZH.skills);
    const tags = d.skills.split(/[,，\s]+/).filter(Boolean);
    h += `<p style="margin-bottom:14px;font-size:13px;line-height:1.8;">${tags.map(t => `<span style="display:inline-block;background:#f0f2f5;padding:2px 10px;border-radius:3px;margin:2px 4px 2px 0;">${escapeHtml(t)}</span>`).join('')}</p>`;
  }

  // Projects
  const projs = d.projects.filter(p => p.name);
  if (projs.length) {
    h += sectionTitle(ZH.projects);
    projs.forEach(p => {
      h += `<div style="margin-bottom:10px;">`;
      h += `<span style="font-weight:600;">${escapeHtml(p.name)}</span>`;
      if (p.tech) h += `<span style="font-size:12px;color:#777;"> — ${escapeHtml(p.tech)}</span>`;
      if (p.description.trim()) h += `<p style="font-size:13px;margin-top:2px;">${escapeHtml(p.description)}</p>`;
      h += `</div>`;
    });
  }

  return h || '<p style="color:#999;text-align:center;">请填写内容</p>';
}

function renderEn(d) {
  const b = d.basic;
  let h = '';

  // Header
  h += `<div style="text-align:center;margin-bottom:20px;">`;
  h += `<h1 style="font-size:26px;font-weight:700;margin-bottom:4px;letter-spacing:1px;text-transform:uppercase;">${escapeHtml(b.name)||'NAME'}</h1>`;
  if (b.title) h += `<p style="font-size:14px;color:#555;">${escapeHtml(b.title)}</p>`;
  const contact = [b.email, b.phone, b.location, b.website].filter(Boolean).join(' | ');
  if (contact) h += `<p style="font-size:12px;color:#777;margin-top:4px;">${escapeHtml(contact)}</p>`;
  h += `</div>`;

  // Summary
  if (d.summary.trim()) {
    h += sectionTitleEn(EN.summary);
    h += `<p style="margin-bottom:14px;font-size:14px;line-height:1.7;">${escapeHtml(d.summary).replace(/\n/g,'<br>')}</p>`;
  }

  // Experience
  const exps = d.experience.filter(e => e.company || e.title);
  if (exps.length) {
    h += sectionTitleEn(EN.experience);
    exps.forEach(e => {
      const dates = e.start ? `${e.start} — ${e.end || EN.present}` : '';
      h += `<div style="margin-bottom:12px;">`;
      h += `<div style="display:flex;justify-content:space-between;align-items:baseline;">`;
      h += `<span style="font-weight:600;">${escapeHtml(e.title||e.company)}</span>`;
      h += `<span style="font-size:12px;color:#777;">${dates}</span>`;
      h += `</div>`;
      if (e.title && e.company) h += `<p style="font-size:13px;color:#555;font-style:italic;">${escapeHtml(e.company)}</p>`;
      if (e.description.trim()) {
        const bullets = e.description.split('\n').filter(Boolean);
        h += `<ul style="margin:4px 0 0 18px;font-size:13px;">`;
        bullets.forEach(b => { h += `<li>${escapeHtml(b)}</li>`; });
        h += `</ul>`;
      }
      h += `</div>`;
    });
  }

  // Education
  const edus = d.education.filter(e => e.school);
  if (edus.length) {
    h += sectionTitleEn(EN.education);
    edus.forEach(e => {
      const dates = e.start ? `${e.start} — ${e.end}` : '';
      h += `<div style="margin-bottom:8px;">`;
      h += `<div style="display:flex;justify-content:space-between;">`;
      h += `<span style="font-weight:600;">${escapeHtml(e.school)}</span>`;
      h += `<span style="font-size:12px;color:#777;">${dates}</span>`;
      h += `</div>`;
      if (e.major || e.degree) h += `<p style="font-size:13px;color:#555;">${escapeHtml([e.degree,e.major].filter(Boolean).join(', '))}</p>`;
      h += `</div>`;
    });
  }

  // Skills
  if (d.skills.trim()) {
    h += sectionTitleEn(EN.skills);
    const tags = d.skills.split(/[,，\s]+/).filter(Boolean);
    h += `<p style="margin-bottom:14px;font-size:13px;line-height:1.8;">${tags.map(t => `<span style="display:inline-block;background:#f0f2f5;padding:2px 10px;border-radius:3px;margin:2px 4px 2px 0;">${escapeHtml(t)}</span>`).join('')}</p>`;
  }

  // Projects
  const projs = d.projects.filter(p => p.name);
  if (projs.length) {
    h += sectionTitleEn(EN.projects);
    projs.forEach(p => {
      h += `<div style="margin-bottom:10px;">`;
      h += `<span style="font-weight:600;">${escapeHtml(p.name)}</span>`;
      if (p.tech) h += `<span style="font-size:12px;color:#777;"> — ${escapeHtml(p.tech)}</span>`;
      if (p.description.trim()) h += `<p style="font-size:13px;margin-top:2px;">${escapeHtml(p.description)}</p>`;
      h += `</div>`;
    });
  }

  return h || '<p style="color:#999;text-align:center;">Fill in your details</p>';
}
```

- [ ] **Step 2: Open in browser and verify**

Expected: Preview card shows formatted resume, zh template uses serif-style sections, en template uses blue titles. Switch between templates works.

- [ ] **Step 3: Commit**

---

### Task 5: Template Font Styling + Section Collapse

**Files:**
- Modify: `index.html`

**Interfaces:**
- Consumes: Template rendering from Task 4, CSS from Task 1
- Produces: Template-specific CSS classes on preview card, collapsible form sections

- [ ] **Step 1: Add template CSS and collapse JS**

Add these styles before `</style>`:

```css
/* Template-specific styles */
.preview-card.zh-template {
  font-family: "Songti SC", "宋体", "Noto Serif CJK SC", serif;
}

.preview-card.en-template {
  font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
}

.preview-card.zh-template h1 { font-family: "Heiti SC", "黑体", "Noto Sans CJK SC", sans-serif; }
.preview-card.en-template h1 { font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; }

/* Section collapse */
.form-section.collapsed .section-content { display: none; }
.form-section.collapsed h3::before { content: '▸ '; }
```

- [ ] **Step 2: Update `updatePreview()` to set template class**

Replace the first two lines of `updatePreview()` with:

```javascript
function updatePreview() {
  const card = document.querySelector('.preview-card');
  card.className = 'preview-card ' + (data.template === 'zh' ? 'zh-template' : 'en-template');
  const html = data.template === 'zh' ? renderZh(data) : renderEn(data);
  card.innerHTML = html;
}
```

- [ ] **Step 3: Update `renderForm()` to wire section collapse**

Add click handlers to section headers. Update the section header rendering. Add this at the beginning of `renderForm()`:

```javascript
// Collapse will be wired after render via event delegation
```

And add this after `renderForm()` definition:

```javascript
// --- Section Collapse ---
document.querySelector('.edit-panel').addEventListener('click', function(e) {
  if (e.target.tagName === 'H3' && e.target.closest('.form-section')) {
    e.target.closest('.form-section').classList.toggle('collapsed');
  }
});
```

Move the event listener binding to after `renderForm()` is called. Add this at the end of the script (before `</script>`):

```javascript
// Re-bind collapse after each form render by including the listener in init
function init() {
  loadData();
  renderForm();
  updatePreview();
}
init();
```

And wrap the init call. Actually, replace the last three lines (`loadData(); renderForm(); updatePreview();`) with:

```javascript
loadData();
renderForm();
updatePreview();

// Event delegation for section collapse (bound once on parent)
document.querySelector('.edit-panel').addEventListener('click', function(e) {
  if (e.target.tagName === 'H3' && e.target.closest('.form-section')) {
    e.target.closest('.form-section').classList.toggle('collapsed');
  }
});
```

- [ ] **Step 4: Open browser and verify**

Expected: Preview card font changes between zh (serif) and en (sans-serif). Form sections collapse/expand on header click.

- [ ] **Step 5: Commit**

---

### Task 6: PDF Export

**Files:**
- Modify: `index.html`

**Interfaces:**
- Consumes: Preview card DOM element from Task 5
- Produces: Export button wired to html2pdf.js with window.print() fallback

- [ ] **Step 1: Add html2pdf.js CDN script tag**

Add before `</head>`:

```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js"></script>
```

- [ ] **Step 2: Update export button and add export logic**

Replace the export button in the HTML:

```html
<button id="export-btn" onclick="exportPDF()" style="padding:12px 32px;background:var(--primary);color:#fff;border:none;border-radius:6px;font-size:16px;cursor:pointer;">导出 PDF</button>
```

Add the export function before `</script>`:

```javascript
function exportPDF() {
  const card = document.querySelector('.preview-card');
  const btn = document.getElementById('export-btn');
  btn.textContent = '导出中...';
  btn.disabled = true;

  const opt = {
    margin: 0,
    filename: (data.basic.name || 'resume') + '-简历.pdf',
    image: { type: 'jpeg', quality: 0.98 },
    html2canvas: { scale: 2, useCORS: true },
    jsPDF: { unit: 'mm', format: 'a4', orientation: 'portrait' }
  };

  if (typeof html2pdf !== 'undefined') {
    html2pdf().set(opt).from(card).save().then(function() {
      btn.textContent = '导出 PDF';
      btn.disabled = false;
    });
  } else {
    // Fallback to browser print
    window.print();
    btn.textContent = '导出 PDF';
    btn.disabled = false;
  }
}
```

- [ ] **Step 3: Add print media CSS**

Add before `</style>`:

```css
@media print {
  body { background: #fff; }
  .edit-panel, .preview-wrapper, #export-btn { display: none !important; }
  .app { display: block; padding: 0; }
  .preview-panel { width: 100%; display: block; }
  .preview-card { box-shadow: none; width: 100%; min-height: auto; padding: 15mm 15mm; }
}
```

- [ ] **Step 4: Open in browser, click export, verify PDF downloads**

Expected: Clicking "导出 PDF" downloads a properly formatted A4 PDF. If CDN blocked, falls back to print dialog.

- [ ] **Step 5: Commit**

---

### Task 7: Responsive Layout + Final Polish

**Files:**
- Modify: `index.html`

**Interfaces:**
- Consumes: Complete app from Task 6
- Produces: Responsive mobile layout, scroll behavior, visual polish

- [ ] **Step 1: Add responsive CSS**

Add before `</style>`:

```css
@media (max-width: 900px) {
  .app {
    flex-direction: column;
    height: auto;
    overflow: auto;
    padding: 10px;
  }
  .edit-panel {
    width: 100%;
    min-width: auto;
    max-height: 50vh;
  }
  .preview-panel {
    width: 100%;
  }
  .preview-card {
    width: 100%;
    min-height: auto;
    padding: 20px;
    transform: none;
  }
}
```

- [ ] **Step 2: Ensure scroll behavior is correct**

Replace the body overflow style:

```css
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  background: var(--bg);
  color: var(--text);
  height: 100vh;
  overflow: auto;
}
```

- [ ] **Step 3: Add subtle visual polish**

Add these additional styles:

```css
/* Smooth transitions */
.preview-card { transition: box-shadow 0.2s; }
.preview-card:hover { box-shadow: 0 4px 20px rgba(0,0,0,0.12); }

/* Button hover */
#export-btn { transition: background 0.2s, transform 0.1s; }
#export-btn:hover { background: #1557b0; }
#export-btn:active { transform: scale(0.98); }

/* Scrollbar styling */
.edit-panel::-webkit-scrollbar { width: 6px; }
.edit-panel::-webkit-scrollbar-thumb { background: #ccc; border-radius: 3px; }
.preview-wrapper::-webkit-scrollbar { width: 6px; }
.preview-wrapper::-webkit-scrollbar-thumb { background: #ccc; border-radius: 3px; }
```

- [ ] **Step 4: Open in browser, resize window, test mobile layout**

Expected: Below 900px, stacks vertically. Scroll works. Buttons have hover effects. No visual glitches.

- [ ] **Step 5: Final commit**
