# Basic Info Restructure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restructure the 基本信息 form and preview header: large 姓名, compact grouped fields (age/gender/hometown/phone/email), and photo upload with base64 storage.

**Architecture:** Single-file change to `index.html`. Update data model, add photo upload + select helpers, rework the basic-info form layout with 2-column grid rows, and update both zh/en preview headers with the photo + new fields.

**Tech Stack:** Vanilla HTML/CSS/JS, localStorage, FileReader API

## Global Constraints

- All changes confined to `index.html`
- Photo stored as base64 data URL in localStorage
- Gender uses `<select>` dropdown (男/女, Male/Female)
- Age uses `<input type="number">`
- Bilingual labels throughout (zh/en)
- Existing sections (summary, experience, education, skills, projects) unchanged

---

### Task 1: Update DEFAULT_DATA and field helpers

**Files:**
- Modify: `index.html:181` (DEFAULT_DATA.basic) and `index.html:401-420` (field helpers)

**Interfaces:**
- Produces: `data.basic` shape `{ name, age, gender, hometown, phone, email, photo }`
- Produces: `selectField(label, value, options, onChange)` → HTML string
- Modifies: `field()` to accept optional `opts` parameter for size hint

- [ ] **Step 1: Update DEFAULT_DATA.basic**

Find the DEFAULT_DATA declaration at line ~181 and replace the `basic` line:

```js
// Old:
basic: { name: '张三', title: '前端工程师', email: 'zhangsan@example.com', phone: '138-0000-0000', location: '上海', website: '' },

// New:
basic: { name: '张三', age: '25', gender: '男', hometown: '广东广州', phone: '138-0000-0000', email: 'zhangsan@example.com', photo: '' },
```

- [ ] **Step 2: Add `selectField()` helper**

Add after the `field()` function (after line ~405):

```js
function selectField(label, value, options, onChange) {
  const opts = options.map(o => `<option value="${escapeHtml(o)}" ${value === o ? 'selected' : ''}>${escapeHtml(o)}</option>`).join('');
  return `<label style="display:block;margin-bottom:12px;">
    <span style="display:block;font-size:13px;color:var(--text-light);margin-bottom:4px;">${label}</span>
    <select onchange="handleInput(this, '${onChange}')" style="width:100%;padding:8px 12px;border:1px solid var(--border);border-radius:4px;font-size:14px;background:#fff;">${opts}</select>
  </label>`;
}
```

- [ ] **Step 3: Add photo upload helper function**

Add after `selectField()`:

```js
function photoField(label, value, onChange) {
  return `<label style="display:block;margin-bottom:12px;">
    <span style="display:block;font-size:13px;color:var(--text-light);margin-bottom:4px;">${label}</span>
    <div style="display:flex;align-items:center;gap:12px;">
      <input type="file" accept="image/*" onchange="handlePhotoUpload(this, '${onChange}')" style="display:none;" id="photo-input">
      <button type="button" onclick="document.getElementById('photo-input').click()" style="padding:8px 16px;border:1px dashed var(--border);border-radius:4px;background:#fafafa;cursor:pointer;font-size:13px;color:var(--text-light);">选择照片</button>
      ${value ? `<img src="${escapeHtml(value)}" style="width:48px;height:48px;object-fit:cover;border-radius:4px;border:1px solid var(--border);">` : '<span style="font-size:12px;color:#999;">未选择</span>'}
    </div>
  </label>`;
}

function handlePhotoUpload(input, path) {
  const file = input.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = function(e) {
    const keys = path.split('.');
    let obj = data;
    for (let i = 0; i < keys.length - 1; i++) obj = obj[keys[i]];
    obj[keys[keys.length - 1]] = e.target.result;
    renderForm();
    updatePreview();
    debouncedSave();
  };
  reader.readAsDataURL(file);
}
```

- [ ] **Step 4: Commit**

```bash
git add index.html
git commit -m "feat: update data model and add select/photo helpers"
```

---

### Task 2: Update basic-info form section layout

**Files:**
- Modify: `index.html:452-462` (the basic info form section inside renderForm)

**Interfaces:**
- Consumes: `photoField()`, `field()`, `selectField()` from Task 1
- Consumes: `data.basic` new shape from Task 1

- [ ] **Step 1: Replace the basic-info section in renderForm()**

Find lines ~452-462 (the `<section class="form-section">` block with "基本信息 / Basic Info") and replace:

```js
// Old:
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

// New:
	    <section class="form-section">
	      <h3>基本信息 / Basic Info</h3>
	      <div class="section-content">
	        ${photoField('照片 / Photo', basic.photo, 'basic.photo')}
	        <div style="margin-bottom:12px;">
	          <span style="display:block;font-size:13px;color:var(--text-light);margin-bottom:4px;">姓名 / Name</span>
	          <input type="text" value="${escapeHtml(basic.name)}" oninput="handleInput(this, 'basic.name')" style="width:100%;padding:12px 16px;border:1px solid var(--border);border-radius:4px;font-size:18px;font-weight:600;">
	        </div>
	        <div style="display:flex;gap:12px;">
	          <div style="flex:1;">
	            <span style="display:block;font-size:13px;color:var(--text-light);margin-bottom:4px;">年龄 / Age</span>
	            <input type="number" min="0" max="120" value="${escapeHtml(basic.age)}" oninput="handleInput(this, 'basic.age')" style="width:100%;padding:8px 12px;border:1px solid var(--border);border-radius:4px;font-size:14px;">
	          </div>
	          <div style="flex:1;">
	            ${selectField('性别 / Gender', basic.gender, ['男', '女'], 'basic.gender')}
	          </div>
	        </div>
	        <div style="display:flex;gap:12px;">
	          <div style="flex:1;">
	            <span style="display:block;font-size:13px;color:var(--text-light);margin-bottom:4px;">籍贯 / Hometown</span>
	            <input type="text" value="${escapeHtml(basic.hometown)}" oninput="handleInput(this, 'basic.hometown')" style="width:100%;padding:8px 12px;border:1px solid var(--border);border-radius:4px;font-size:14px;">
	          </div>
	          <div style="flex:1;">
	            <span style="display:block;font-size:13px;color:var(--text-light);margin-bottom:4px;">电话 / Phone</span>
	            <input type="text" value="${escapeHtml(basic.phone)}" oninput="handleInput(this, 'basic.phone')" style="width:100%;padding:8px 12px;border:1px solid var(--border);border-radius:4px;font-size:14px;">
	          </div>
	        </div>
	        <div style="margin-bottom:12px;">
	          <span style="display:block;font-size:13px;color:var(--text-light);margin-bottom:4px;">邮箱 / Email</span>
	          <input type="text" value="${escapeHtml(basic.email)}" oninput="handleInput(this, 'basic.email')" style="width:100%;padding:8px 12px;border:1px solid var(--border);border-radius:4px;font-size:14px;">
	        </div>
	      </div>
	    </section>
```

- [ ] **Step 2: Commit**

```bash
git add index.html
git commit -m "feat: restructure basic-info form with photo, large name, compact grid"
```

---

### Task 3: Update zh-template preview header

**Files:**
- Modify: `index.html:233-241` (renderZh header section)

**Interfaces:**
- Consumes: `data.basic` new shape from Task 1

- [ ] **Step 1: Replace the zh-template header in renderZh()**

Find lines ~233-241 (the `// Header` block inside `renderZh`) and replace:

```js
// Old:
	  // Header
	  h += `<div style="text-align:center;margin-bottom:20px;">`;
	  h += `<h1 style="font-size:26px;font-weight:700;margin-bottom:4px;letter-spacing:2px;">${escapeHtml(b.name)||'姓名'}</h1>`;
	  const subtitle = [b.title, b.location].filter(Boolean).join(' | ');
	  if (subtitle) h += `<p style="font-size:14px;color:#555;">${escapeHtml(subtitle)}</p>`;
	  const contact = [b.email, b.phone, b.website].filter(Boolean).join('  |  ');
	  if (contact) h += `<p style="font-size:12px;color:#777;margin-top:4px;">${escapeHtml(contact)}</p>`;
	  h += `</div>`;

// New:
	  // Header
	  h += `<div style="display:flex;align-items:center;gap:20px;margin-bottom:24px;">`;
	  if (b.photo) {
	    h += `<img src="${escapeHtml(b.photo)}" style="width:80px;height:100px;object-fit:cover;border-radius:4px;flex-shrink:0;">`;
	  }
	  h += `<div style="flex:1;">`;
	  h += `<h1 style="font-size:26px;font-weight:700;margin-bottom:6px;letter-spacing:2px;">${escapeHtml(b.name)||'姓名'}</h1>`;
	  const details = [
	    b.age ? b.age + '岁' : '',
	    b.gender,
	    b.hometown ? '籍贯: ' + b.hometown : ''
	  ].filter(Boolean).join(' | ');
	  if (details) h += `<p style="font-size:13px;color:#666;margin-bottom:2px;">${escapeHtml(details)}</p>`;
	  const contact = [b.phone, b.email].filter(Boolean).join(' | ');
	  if (contact) h += `<p style="font-size:13px;color:#666;">${escapeHtml(contact)}</p>`;
	  h += `</div></div>`;
```

- [ ] **Step 2: Commit**

```bash
git add index.html
git commit -m "feat: update zh-template preview header with photo and new fields"
```

---

### Task 4: Update en-template preview header

**Files:**
- Modify: `index.html:314-320` (renderEn header section)

**Interfaces:**
- Consumes: `data.basic` new shape from Task 1

- [ ] **Step 1: Replace the en-template header in renderEn()**

Find lines ~314-320 (the `// Header` block inside `renderEn`) and replace:

```js
// Old:
	  // Header
	  h += `<div style="text-align:center;margin-bottom:20px;">`;
	  h += `<h1 style="font-size:26px;font-weight:700;margin-bottom:4px;letter-spacing:1px;text-transform:uppercase;">${escapeHtml(b.name)||'NAME'}</h1>`;
	  if (b.title) h += `<p style="font-size:14px;color:#555;">${escapeHtml(b.title)}</p>`;
	  const contact = [b.email, b.phone, b.location, b.website].filter(Boolean).join(' | ');
	  if (contact) h += `<p style="font-size:12px;color:#777;margin-top:4px;">${escapeHtml(contact)}</p>`;
	  h += `</div>`;

// New:
	  // Header
	  h += `<div style="display:flex;align-items:center;gap:20px;margin-bottom:24px;">`;
	  if (b.photo) {
	    h += `<img src="${escapeHtml(b.photo)}" style="width:80px;height:100px;object-fit:cover;border-radius:4px;flex-shrink:0;">`;
	  }
	  h += `<div style="flex:1;">`;
	  h += `<h1 style="font-size:26px;font-weight:700;margin-bottom:6px;letter-spacing:1px;text-transform:uppercase;">${escapeHtml(b.name)||'NAME'}</h1>`;
	  const details = [
	    b.age ? 'Age ' + b.age : '',
	    b.gender === '男' ? 'Male' : (b.gender === '女' ? 'Female' : ''),
	    b.hometown || ''
	  ].filter(Boolean).join(' | ');
	  if (details) h += `<p style="font-size:13px;color:#666;margin-bottom:2px;">${escapeHtml(details)}</p>`;
	  const contact = [b.phone, b.email].filter(Boolean).join(' | ');
	  if (contact) h += `<p style="font-size:13px;color:#666;">${escapeHtml(contact)}</p>`;
	  h += `</div></div>`;
```

- [ ] **Step 2: Commit**

```bash
git add index.html
git commit -m "feat: update en-template preview header with photo and new fields"
```

---

### Task 5: Verify and fix edge cases

**Files:**
- Verify: `index.html`

- [ ] **Step 1: Open index.html in browser and verify**

Run: Open `index.html` in a browser and check:
- Form renders with photo upload, large name field, compact grid rows
- Upload a photo — thumbnail appears in form and photo shows in preview
- Switch between zh/en templates — both preview headers show correctly
- Fill in all fields — preview reflects all data
- Existing sections (summary, experience, etc.) still work
- localStorage save/load still works with new fields
- Old localStorage data with removed fields (title, location, website) doesn't crash

- [ ] **Step 2: Add backward-compat guard in loadData()**

Add a migration step after `loadData()`:

```js
// In loadData(), after JSON.parse:
// Migrate old basic fields if present
if (data.basic) {
  ['title', 'location', 'website'].forEach(k => delete data.basic[k]);
  if (data.basic.age === undefined) data.basic.age = '';
  if (data.basic.gender === undefined) data.basic.gender = '';
  if (data.basic.hometown === undefined) data.basic.hometown = '';
  if (data.basic.photo === undefined) data.basic.photo = '';
}
```

- [ ] **Step 3: Commit (if changes made)**

```bash
git add index.html
git commit -m "fix: add backward-compat migration for old basic fields"
```

---

### Task 6: Responsive polish for preview header

**Files:**
- Modify: `index.html` — the two preview header blocks from Tasks 3 and 4

- [ ] **Step 1: Add a subtle separator line under the header**

In both `renderZh()` and `renderEn()`, add a bottom border to the header div:

Change the header div style from `margin-bottom:24px` to `margin-bottom:24px;padding-bottom:16px;border-bottom:1px solid #e8e8e8;`

- [ ] **Step 2: Verify preview layout on narrow viewports**

Check that the flex layout with photo doesn't break on narrow preview cards.

- [ ] **Step 3: Commit**

```bash
git add index.html
git commit -m "feat: add header separator line and responsive polish"
```
