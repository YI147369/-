# Resume Builder — Design Spec

## Overview

A single HTML file that lets users fill in resume content and preview/export it as PDF. Two templates (Chinese, English), real-time preview, one-click PDF export.

## Tech Stack

- Single HTML file (HTML + CSS + vanilla JS)
- html2pdf.js via CDN for one-click PDF export
- CSS custom properties for template theming
- No build step, no dependencies beyond html2pdf.js CDN

## Architecture

### File Structure

```
个人简历/
├── index.html          # The entire app
├── docs/superpowers/specs/2026-06-23-resume-builder-design.md
```

### Layout: Two-Column

```
┌──────────────────────┬──────────────────────────────┐
│   Edit Panel (40%)   │    Preview Panel (60%)        │
│                      │                               │
│  Template toggle     │                              │
│  (中文 | English)    │   A4-ratio card               │
│                      │   ┌──────────────────────┐   │
│  Collapsible          │   │                       │   │
│  sections:            │   │  Real-time rendered    │   │
│  - Basic Info         │   │  resume                │   │
│  - Summary            │   │                       │   │
│  - Work Experience    │   │                       │   │
│  - Education          │   │                       │   │
│  - Skills             │   │                       │   │
│  - Projects           │   │                       │   │
│                      │   └──────────────────────┘   │
│                      │                               │
│                      │  [Export PDF] button          │
└──────────────────────┴──────────────────────────────┘
```

- Edit panel scrolls independently
- Preview card fixed, scrolls if content overflows
- Template switch in edit panel header
- Export button below preview

## Data Model

All data stored in a single JS object, persisted to localStorage.

```js
{
  template: 'zh' | 'en',
  basic: {
    name: '',           // 姓名 / Name
    title: '',          // 职位 / Title
    email: '',
    phone: '',
    location: '',
    website: ''         // 个人网站/LinkedIn
  },
  summary: '',          // 个人简介 / Professional Summary
  experience: [         // 工作经历 / Work Experience
    {
      company: '',
      title: '',
      start: '',
      end: '',          // 空表示至今 / empty = Present
      description: ''   // 支持换行，每行一个要点
    }
  ],
  education: [          // 教育背景 / Education
    {
      school: '',
      major: '',
      degree: '',       // 本科/硕士 etc.
      start: '',
      end: ''
    }
  ],
  skills: '',           // 逗号或空格分隔的技能标签
  projects: [           // 项目经验 / Projects
    {
      name: '',
      description: '',
      tech: '',         // 用到的技术栈
      url: ''
    }
  ]
}
```

## Modules

### 1. Form Engine

- Each section renders input fields based on a schema config
- Array sections (experience, education, projects) have add/delete buttons
- Input events update the central data object, which triggers re-render of preview
- Collapsible sections toggle open/close, all open by default

### 2. Preview Engine

- Renders the A4-sized preview card from the data object
- Two rendering functions: `renderZh(data)` and `renderEn(data)`
- Switching template calls the appropriate render function
- Empty fields: hide the field entirely (don't show blank labels)

### 3. Template System

Two templates defined as render functions:

**Chinese (zh)**:
- Serif font (思源宋体/宋体 fallback)
- Black/dark-gray palette
- Thin separator lines between sections
- Generous whitespace
- Contact info in a single row with icon+text
- Section title: bold left-aligned, no background

**English (en)**:
- Sans-serif font (system stack)
- Dark palette with blue accent on section titles
- Slightly tighter spacing
- Contact info single row, pipe-separated
- Section title: blue colored, uppercase

Both templates render the same sections in the same order. Template-specific labels (section titles, "Present" vs "至今") are handled by a labels lookup.

### 4. PDF Export

- html2pdf.js loaded via CDN (`<script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js">`)
- Export button captures the preview DOM element
- Config: A4 paper, no margins, scale 2 for sharpness
- Fallback: if CDN fails to load, the button triggers `window.print()` with `@media print` CSS

### 5. localStorage Persistence

- Save on every data change (debounced 500ms)
- Restore on page load
- Key: `resume-builder-data`

## Edge Cases

| Case | Handling |
|------|----------|
| Empty fields | Hide the field/label in preview, show placeholder in form |
| Long text overflow | Preview card handles overflow with `overflow-wrap: break-word` |
| Many experience entries | Preview scales content to fit A4; edit panel scrolls |
| CDN failure | Export button falls back to browser print dialog |
| First load (no localStorage) | Show default empty form with placeholder example text |
| Mobile viewport | Stack columns vertically, preview below edit |

## Non-Goals

- No drag-and-drop section reordering (sections are fixed order)
- No color customization (two templates only)
- No photo/avatar upload
- No server-side storage
- No multi-page resume support

## Success Criteria

1. User opens `index.html` in browser, sees edit form and preview side by side
2. Typing in edit panel updates preview in real time
3. Switching template changes preview styling immediately, preserves all data
4. Clicking "Export PDF" downloads a well-formatted A4 PDF
5. Closing and reopening the page restores previously entered data
