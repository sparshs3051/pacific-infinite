# Pacific Infinite Technology: website handover

## What is in this folder

| Item | Purpose |
|---|---|
| `preview/index.html` | Offline copy of the site. Double-click to view. Forms do not send here. |
| `pacific-infinite-theme.zip` | Upload this to WordPress. |
| `theme/pacific-infinite/` | Theme source. |
| `source/build.py` | All original page text; regenerates the preview, zip and starter content. |

**Built as a custom WordPress theme, not Astra/Kadence + Elementor.** Pages are normal WordPress pages edited with the built-in block editor. Forms and the project portfolio are part of the theme, so Elementor and Fluent Forms are not needed.

## Before you install: confirm the name

The supplied logo says "Pacific **Infinity** Technology". The written brief says "Pacific **Infinite** Technology". This build uses **Infinite** and only the P symbol from the logo. Settle this before buying a domain or printing anything.

## Install

1. Buy a domain and WordPress hosting (PHP 7.4 or newer) and turn on SSL (HTTPS). Use a fresh WordPress site.
2. In WordPress: **Appearance > Themes > Add New > Upload Theme**, choose the zip, then **Activate**.
3. Activation creates the 16 pages, both menus, the home page setting and permalinks. It does not overwrite existing pages.
4. Delete WordPress's "Sample Page" and "Hello world" post.

## Configure

**Appearance > Customize > Company Details:** business email, phone, WhatsApp number, LinkedIn URL, address, form recipient and Google Analytics 4 ID. Empty items show "[To be added]"; the WhatsApp button stays hidden until a number is set.

**Email (required):** install an SMTP plugin such as WP Mail SMTP, connect your business mailbox, then submit both forms and confirm the emails arrive. Every submission is also saved under **Submissions** in WordPress, with a note if the email failed.

**Logo:** to use a final full logo, set it under Appearance > Customize > Site Identity (header only).

## Editing

| To change | Go to |
|---|---|
| Page text and images | Pages > edit |
| Menu | Appearance > Menus |
| Contact details | Appearance > Customize |
| Projects | Projects > Add New (title, project type, details box, featured image, gallery) |
| Vacancies | Edit the Careers page, "Current Vacancies" section |
| Form fields | `inc/forms.php` (developer) |

Publish projects only with written client permission.

## Recommended plugins

| Plugin | Why |
|---|---|
| WP Mail SMTP | Reliable form email |
| Wordfence | Security and login protection |
| UpdraftPlus | Scheduled off-site backups |
| Rank Math | Sitemap and SEO control; titles and descriptions are already filled in |
| LiteSpeed Cache | Only if the host runs LiteSpeed. Exclude /contact-us/ and /careers/ |

## Security

- Uploads: 10 MB limit, limited file types, random non-executable names, `.htaccess` blocks web access, download for administrators only.
- **On Nginx hosting `.htaccess` is ignored.** Ask the host to deny access to `/wp-content/uploads/pit-private/`.
- Set the server's `upload_max_filesize` and `post_max_size` to at least 12 MB.
- Spam control: hidden trap field, timing check, 5 submissions per hour per address. Add Cloudflare Turnstile if spam gets through.
- Scan received files before opening them. Use strong passwords and two-factor login.

## Design system

- Colors: Navy `#142B45`, Steel Blue `#253B50`, Orange `#F28C28`, Light Grey `#F3F5F7`, White. Small orange-toned labels on light backgrounds use a darker shade for readability.
- Type: Montserrat headings, Inter body (Google Fonts).
- Width 1280 px; section spacing 88 / 68 / 52 px (desktop / tablet / mobile); 3 px corners.
- Full menu above 1240 px, hamburger below (nine links plus a button need the room).

## Pages

`/` `about-us` `services` `structural-steel-detailing` `3d-steel-modeling` `shop-erection-drawings` `bim-coordination` `connection-detailing` `technology` `industries` `projects` `quality-assurance` `careers` `contact-us` `privacy-policy` `terms-and-conditions`

## Images

- `photo-*.jpg`: licensed photos from Wikimedia Commons. **Not company projects.** Credits are on the Terms page; keep them while the photos are in use.
- `model-*.svg`, `drawing-*.svg`, `bim-*.svg`: illustrations made for this site and labeled as such. They are not Tekla or SDS2 screenshots.

Replace with your own material when approved. Suggested sizes:

| Use | Size | File name pattern |
|---|---|---|
| Hero banner | 1920 x 1080 | `photo-hero-subject.jpg` |
| Cards | 1200 x 750 | `project-name-01.jpg` |
| Software screenshots | 1600 x 900 | `tekla-model-01.png`, `sds2-model-01.png` |
| Drawing samples | 1600 x 1130 | `shop-drawing-01.png` |

Wanted: 3-5 Tekla and 3-5 SDS2 screenshots, 3-5 shop and 2-3 erection drawing samples, 2-3 coordination images, 4-6 case studies, team and office photos. Give each a descriptive alt text.

## Launch checklist

- [ ] Company name spelling and logo settled
- [ ] Contact details entered; both forms tested with real email
- [ ] All page text read and approved. In particular, confirm the process statements (checking stages, how queries and revisions are handled, project-file care) match how you actually work
- [ ] Privacy Policy and Terms completed (bracketed items) and legally reviewed
- [ ] HTTPS on; security and backup plugins configured; a backup restore tried
- [ ] Settings > Reading: search engines allowed
- [ ] Google Search Console verified; `/wp-sitemap.xml` (or Rank Math's sitemap) submitted
- [ ] Google Analytics ID added (check whether you need a cookie notice)
- [ ] Checked on a real phone

## What was tested

On a local WordPress (PHP 8.3): all 16 pages at 1440, 1024, 768, 390 and 360 px for broken links and images, sideways overflow and script errors; block editor validity; both forms including rejection cases; protected downloads; menus; project filters and detail page.

**Not tested:** real email delivery, your hosting server, Safari or Firefox, physical phones, a formal accessibility audit, page-speed scores.
