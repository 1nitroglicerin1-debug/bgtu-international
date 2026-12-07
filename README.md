# BGTU International — сайт Центра международного сотрудничества БГТУ

Многостраничный статичный сайт для иностранных абитуриентов Брянского государственного технического университета (20+ страниц: поступление, визы, миграционный учёт, кампус, стоимость, гид по Брянску).

## Прод

- **URL:** https://bgtu.147.45.79.104.sslip.io/
- **Сервер:** Aeza VPS `147.45.79.104`, пользователь `root`, ключ `~/.ssh/id_ed25519`
- **Каталог сайта:** `/var/www/bgtu`
- **nginx:** `/etc/nginx/sites-available/bgtu` → `sites-enabled/bgtu` (рядом живут `creatureofnight.online` и `lotm`, их не трогать)
- **SSL:** Let's Encrypt через certbot для `bgtu.147.45.79.104.sslip.io` (автопродление настроено)

## Деплой

```powershell
python _deploy.py
```

Скрипт: rsync/paramiko-загрузка файлов в `/var/www/bgtu`, права 755/644, `nginx -t`, `systemctl reload nginx`, проверка HTTP-кодов главной и внутренней страницы.

## Структура

| Файл | Раздел |
|------|--------|
| `index.html` | Главная |
| `history.html` | История университета |
| `admission-steps.html` | Как поступить |
| `admission-rules.html` | Правила приёма |
| `documents.html` | Требования к документам |
| `programs.html` | Программы обучения |
| `tuition.html` | Стоимость обучения |
| `russian-courses.html` | Курсы «Русский язык» |
| `invitation.html` | Оформление приглашения |
| `visa-process.html` | Учебная виза |
| `migration-rules.html` | Миграционный учёт |
| `med-insurance.html` | ДМС |
| `med-exam.html` | Медосмотр и дактилоскопия |
| `campus.html` / `rules-campus.html` | Общежития и правила проживания |
| `living-costs.html` | Цены в Брянске |
| `city-guide.html` | Гид по Брянску |
| `student-club.html` | Клуб иностранных студентов |
| `security.html` | Безопасность |
| `contacts.html` | Контакты |
| `testimonials.html` | Отзывы |
| `privacy.html` | Политика конфиденциальности |
| `en.html` / `fr.html` | Языковые заглушки |

Общие части: `header.js` (шапка + мега-меню), `footer.js` (футер), `theme.css`, `theme.js`, `unify-hero.css`, `specialties.js`, `images/`.

`drafts/` — исходные черновики страниц в `.txt` (архив, на прод не выкладывается).

## Технологии

HTML5, Tailwind CSS (CDN), Font Awesome 6, GSAP + ScrollTrigger, Google Fonts (Inter + Playfair Display). Сервер не требуется — статика.

## Цветовая схема

| Цвет | HEX | Назначение |
|------|-----|------------|
| Синий | `#003366` | Основной брендовый |
| Жёлтый | `#EAB308` | Акцент, CTA |
| Зелёный | `#10B981` | Успех, чек-листы |
| Красный | `#EF4444` | Предупреждения |
| Светлый | `#F8FAFC` | Фоны секций |

## Контакты

- Email: inter@tu-bryansk.ru
- Телефон: +7 (4832) 58-82-74
- Адрес: г. Брянск, бульвар 50-летия Октября, 7
