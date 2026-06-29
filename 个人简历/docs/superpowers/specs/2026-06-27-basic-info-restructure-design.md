# Basic Info Restructure Design

## Goal

Restructure the 基本信息 (Basic Info) form section: make 姓名 a large standalone field, group remaining fields compactly, and add photo upload.

## Data Model

Replace `basic: { name, title, email, phone, location, website }` with:

```js
basic: {
  name: '',
  age: '',
  gender: '',
  hometown: '',
  phone: '',
  email: '',
  photo: ''  // base64 data URL, empty = no photo
}
```

## Form Layout

```
┌─────────────────────────────────┐
│ 基本信息 / Basic Info           │
├─────────────────────────────────┤
│  [     Photo Upload Area     ]  │  ← click/drag to upload, thumbnail preview
│                                 │
│  姓名 / Name                    │
│  [       oversized input     ]  │  ← full width, larger font + padding
│                                 │
│  年龄 / Age    性别 / Gender    │  ← 2-column row, compact
│  [number]      [dropdown]       │
│                                 │
│  籍贯 / Hometown  电话 / Phone  │  ← 2-column row, compact
│  [text]           [text]        │
│                                 │
│  邮箱 / Email                   │  ← full width
│  [text]                         │
└─────────────────────────────────┘
```

## Preview (zh-template) Header

```
┌──────────────────────────────────────┐
│  [Photo]   张三                      │  ← photo left, name large
│            25岁 | 男 | 籍贯: 广东     │  ← detail line, small gray
│            138-xxxx | xx@xx.com      │  ← contact line
└──────────────────────────────────────┘
```

## Preview (en-template) Header

```
┌──────────────────────────────────────┐
│  [Photo]   ZHANG SAN                 │  ← photo left, name large uppercase
│            Age 25 | Male | Hometown  │
│            phone | email             │
└──────────────────────────────────────┘
```

## Implementation

- `field()` → `field(label, value, onChange, opts)` with optional `size` and `type` params
- Photo: file input with FileReader → base64, stored in localStorage alongside other data
- Gender: `<select>` with 男/女 (zh) or Male/Female (en)
- Age: `<input type="number" min="0" max="120">`
- Update `renderZh()` and `renderEn()` header to reflect new fields
- Update `DEFAULT_DATA` with new field defaults
- Bilingual labels throughout
