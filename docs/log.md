# Ημερολόγιο εργασίας

Τι έκανα κάθε μέρα, για να γράψω στο τέλος τη Μεθοδολογία. Οι αποφάσεις και ο
λόγος τους είναι στο decisions.md, οι υποθέσεις για κάθε διόρθωση στο
docs/verification/.

## 4/10/2026
- Audit του Semrush στο edge.dmsm2026.neuroverse.gr (mega export 20261004).
- Οι εσωτερικές σελίδες βγάζουν 404. Το Semrush είδε μόνο 22 URLs.

## 4/11/2026
- Φάση 1 του εργαλείου: ingest.py (διαβάζει το export) και catalog_check.py
  (ελέγχει τον κατάλογο και δείχνει τι καλύπτει).
- Πρώτος κατάλογος με 6 διορθώσεις (F01–F06), όλες hypothesis.
- Πρώτο αποτέλεσμα: 10 είδη προβλημάτων, 75 εμφανίσεις, 2 διορθώσεις καλύπτουν
  τις 41 (55%), σύμφωνα με τις υποθέσεις του καταλόγου.

## 9/11/2026
- Τα threads C και D ξαναγράφτηκαν για την ιδέα που δηλώθηκε: C1, C2, D1, D2.
- Νέο crawl στο Semrush. Νέο πρόβλημα: Broken internal JavaScript and CSS
  files (16, error).
- Έλεγχος σοβαρότητας στο Semrush: και οι 10 του καταλόγου ταιριάζουν.
- Απόφαση 8: κάθε διόρθωση ελέγχεται, η πρόβλεψη γράφεται πριν τη δοκιμή.

## 10/11/2026
- Subdomain clone1.edge.dmsm2026.neuroverse.gr στο cPanel, πιστοποιητικό από
  το AutoSSL.
- Το clone με το Softaculous σταμάτησε στο 95%: ο κοινός λογαριασμός του
  μαθήματος γέμισε (7,76 / 7,81 GB, 99,28%). Καθαρισμός και παύση. Απόφαση 9.
- F01.md: αλυσίδα, πηγές (WordPress, Semrush, Google) και πρόβλεψη, με commit
  πριν τη δοκιμή.
- F02–F06: αλυσίδες και πηγές (Lighthouse, RFC 6797, Google, Semrush).

## 13/11/2026
- Βάρη στο config.yaml: η σειρά error > warning > notice είναι του Semrush,
  τα 3/2/1 δική μου επιλογή. Απόφαση 4 ενημερώθηκε, θα γίνει ανάλυση
  ευαισθησίας.
- Issues #1–#7 στο GitHub για τις εκκρεμότητες.

## 16/11/2026
- Πηγή του Semrush για το Uncached JS/CSS.
- Το plugin cache είναι το WP-Optimize 4.5.3: page caching ενεργό (μόνο 2
  αρχεία), η καρτέλα Static file headers κενή.
- Ένα CSS του site δεν έχει Cache-Control ούτε Expires. Server: nginx.
- Η σελίδα 404 του /σχετικα/ είναι του Apache (ο nginx είναι μπροστά).
- Το /index.php/σχετικα/ φτάνει στο WordPress: 301 από το Polylang προς το
  /σχετικα/, που βγάζει 404. Η σελίδα υπάρχει, χαλασμένοι είναι μόνο οι
  κανόνες rewrite.
- 35 ενημερώσεις εκκρεμούν. Δεν εφαρμόζονται μέχρι το τέλος των δοκιμών
  (απόφαση 10).
- Χρονόμετρο με αυτόματο έλεγχο λύσης (checks.py, timer_app.py), τεκμηρίωση στο docs/timer.md.

## 17/11/2026
- Πρώτη εκτέλεση του checks.py στο κανονικό site. Αποτέλεσμα:
```
--  F01_routing                  0/19  όχι ακόμα: /σχετικα/ (404), /en/home/ (404), /2026/01/ (404) και άλλα 16
--  F02_browser_caching          0/38  λείπει από 38: wpo-minify-header-contact-form-71777819143.min.css, wpo-minify-header-widgetopts-styles1777819162.min.css, wpo-minify-header-woocommerce-layout1777819165.min.css
--  F03_hsts                     0/1  λείπει το Strict-Transport-Security
--  F04_home_meta_description    0/1  δεν υπάρχει
--  F05_home_content             1/2  288 λέξεις, αναλογία 2.2%
--  F06_llms_txt                 0/1  όχι ακόμα: /llms.txt (404)
```
- Σύγκριση με τη χειροκίνητη διάγνωση της 16/11 (F01.md, F02.md): F01 και F02 ταιριάζουν (F01.md, F02.md). F03–F06 δεν έχουν ελεγχθεί ακόμα με το χέρι

## 5/12/2026
- Πεδίο δοκιμών F01–F04, οι F05 και F06 έγιναν `in_scope: false` (απόφαση 15). Έλεγξα ότι καμία από τις F01–F04 δεν τις λύνει, εκτός αν ενεργοποιηθεί το llms.txt του Yoast, που δεν το ενεργοποιώ.
- Κώδικας (commit 47dd2a7): `in_scope` στο fixes.yaml και στο `checks.load_fixes` (`--all` για όλες), `run_info` και `all_solved` στο χρονόμετρο. Το παράθυρο του `all_solved` δεν έχει δοκιμαστεί σε πραγματικό τρέξιμο.
- Νέο docs/protocol.md (προσχέδιο): πεδίο, «ίδιο τελικό αποτέλεσμα» (A1 δεσμευτικό, A2 και A3 δευτερεύοντα), σειρά Semrush (B1, πρόταση), τι καταγράφω σε κάθε re-audit, όρια των ελέγχων.
- Εκκρεμούν: επιβεβαίωση B1 και κανόνα ισοβαθμίας από τον επιβλέποντα, κανόνας για διόρθωση που χαλάει, ορισμός παύσεων, είδη εξάρτησης, ερευνητικό ερώτημα, πηγές `TODO` στο fixes.yaml, επαλήθευση Chvátal 1979 και Smith 1956.

## 14/12/2026
- Review του repo (10/12) και συζήτηση για το αν αρκούν 4 διορθώσεις για το ερευνητικό ερώτημα. Οι σκέψεις (μέτρο σύγκρισης, μέγεθος υλικού, συνθετικά προβλήματα, προφίλ από δημόσια sites, ερωτήσεις για τον επιβλέποντα) είναι στο docs/ideas.md. Δεν είναι αποφάσεις και δεν άλλαξαν το protocol.md.
- Σκέψεις για θεωρητική τεκμηρίωση του κανόνα σειράς (πηγές Smith, Chvátal, Lawler/Sidney, εφεδρικές επιλογές, τεκμηρίωση Semrush για τη σειρά αναφοράς) στο docs/ideas.md, ενότητα 10. Δεν είναι απόφαση και δεν άλλαξε το protocol.md.

## 17/12/2026
- Τεκμηρίωση της σειράς Semrush (docs/ideas.md, ενότητα 10). Ανοίχτηκαν και επιβεβαιώθηκαν με στιγμιότυπο οι σελίδες KB 542 (14/12) και KB 114, KB 541, KB 540 (17/12): errors πρώτα, μετά warnings και notices. Το KB 1184 δεν βρέθηκε και δεν χρησιμοποιείται.
- Υποψήφιος κανόνας ισοβαθμίας από το εργαλείο: «Top issues» κατά κατηγορία και πλήθος σελίδων (KB 540). Η φράση δεν διευκρινίζει πώς συνδυάζονται τα δύο κριτήρια. Πρόταση. Το B1 και ο κανόνας ισοβαθμίας μένουν χωρίς επιβεβαίωση από τον επιβλέποντα.
- Τα KB 114 και KB 541 δεν συμφωνούν ξεκάθαρα για τα notices. Το KB 541 στηρίζει το βάρος 0 (3/2/0) μόνο έμμεσα, γιατί τα βάρη μου αφορούν τη σειρά διορθώσεων και όχι το Site Health. Λεπτομέρειες στο ideas.md.
- Προτάσεις από το KB 114 για το πρωτόκολλο (να μην αποκλείονται checks, ίδιες ρυθμίσεις JS rendering και crawl source στις δύο σειρές) καταγράφηκαν στο ideas.md. Δεν μπήκαν στο protocol.md.

## 19/12/2026
- Backup του edge.dmsm2026.neuroverse.gr πριν από οποιαδήποτε δοκιμή. Ώρα: 5:23 PM (ώρα Ελλάδας). Μόνο ο φάκελος και η βάση του edge, τίποτα άλλο από τον κοινό λογαριασμό.
- Βάση: dmsm2026_edge (όπως στο DB_NAME του wp-config.php), αρχείο .sql.gz, 1.587 KB.
- Αρχεία, σε ξεχωριστά zip επειδή το ενιαίο zip του φακέλου (περίπου 763 MB) κόλλησε: themes 53.523 KB, uploads 90.435 KB, plugins 130.100 KB, υπόλοιπο wp-content 7.837 KB, ρίζα του site (αρχεία πυρήνα, wp-config.php, .htaccess και ξένα αρχεία) 88,85 KB.
- Το υπόλοιπο wp-content περιέχει backuply, backups-dup-lite, fonts, imunify-security, jetpack-waf, languages, maintenance, mu-plugins, speedycache-config, upgrade, upgrade-temp-backup, wpbackitup_backups, wpbackitup_restore, wpo-cache και τα αρχεία advanced-cache.php, db.php, index.php, maintenance.php. Το cache δεν μπήκε στο backup.
- Τα αρχεία του backup είναι τοπικά, έξω από το repo. Τα zip που δημιουργήθηκαν στον server σβήστηκαν μετά το κατέβασμα.
- Κατάσταση του toggle llms.txt του Yoast (Settings > Site features): ανενεργό. Δεν το ενεργοποίησα. Καμία ενημέρωση plugins.
- Παρατήρηση 1: στη ρίζα του site υπάρχουν αρχεία που δεν είναι του WordPress (1.php, bless241.php, CVC.php, czq.php, dff.php, em.php, em7.php, F.gz, w.zip). Δεν τα άνοιξα και δεν τα άλλαξα. Η προέλευσή τους είναι άγνωστη. Θα αναφερθούν στον υπεύθυνο του λογαριασμού του μαθήματος.
- Παρατήρηση 2: το wp-content/db.php είχε 93 bytes και δικαιώματα 0777 (ημερομηνία 9/5/2026) στη λίστα του File Manager γύρω στις 20:19. Στο zip του backup και στο αρχείο που κατέβηκε αργότερα (~20:25) είναι άδειο (0 bytes). Αιτία άγνωστη. Το αρχικό περιεχόμενο δεν έχει αντίγραφο.

## 20/12/2026
- Δημιουργία clone1 (clone1.edge.dmsm2026.neuroverse.gr). Η παλιά μερική βάση dmsm2026_clone1 (20,06 MB, χωρίς εγγραφή στο Softaculous) διαγράφηκε πριν από τη νέα κλωνοποίηση. Ο φάκελος clone1.edge… είχε μόνο αρχεία του cPanel.
- Κλωνοποίηση του edge με Softaculous (Clone Installation). Τα αρχεία γράφτηκαν γύρω στις 18:32–18:33. Μήνυμα: «Congratulations, the installation was cloned successfully». Βάση του κλώνου: dmsm2026_clone1.
- Έλεγχοι μετά την κλωνοποίηση: βάση dmsm2026_clone1 28,23 MB (edge 27,59 MB). siteurl και home = https://clone1.edge.dmsm2026.neuroverse.gr. Η διεύθυνση έμεινε στο clone1 κατά το άνοιγμα του site. Disk Usage: 8,3 GB (70,85%) πριν, 9,16 GB (78,16%) μετά, από 11,72 GB.
- Τα ξένα αρχεία της ρίζας του edge (1.php, bless241.php, CVC.php, czq.php, dff.php, em.php, em7.php, F.gz, w.zip) δεν υπάρχουν στη ρίζα του clone1. Δεν αντιγράφηκαν.
- wp-content/db.php: στο clone1 εμφανίζεται ως symlink (εικονίδιο συντόμευσης στο File Manager) 100 bytes, 0777. Στο edge ήταν 93 bytes, 0777, ημερομηνία 9/5/2026 (βλ. 19/12). Δεν εμφανίζεται καρτέλα Drop-in στα Πρόσθετα του clone1. Ο στόχος της συντόμευσης δεν ελέγχθηκε και το αρχείο δεν αγγίχτηκε.
- Έλεγχος F01: τρεις διευθύνσεις βγάζουν 404 και στο clone1, όπως στο edge, με την ίδια σελίδα 404. Η αρχική ανοίγει.
- Ευρετηρίαση: στον κώδικα της αρχικής το clone1 έχει «noindex, nofollow» και το edge «index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1». Το /robots.txt του clone1 βγάζει 404 (στο edge ελέγχθηκε). Η σύγκριση σάρωσης Semrush edge και clone1, λόγω της διαφοράς αυτής, εκκρεμεί.
- Backup clone1 πριν από οποιαδήποτε δοκιμή, τοπικά, εκτός repo, στον φάκελο clone1_backup_2026-12-20. Ώρες αρχείων στον υπολογιστή: themes_clone1.zip 52,2 MB (19:57), plugins_clone1.zip 135 MB (19:59), uploads_clone1.zip 88,3 MB (20:03), clone1_wpcontent_other.zip 7,65 MB (20:12), clone1_root.zip 58,9 KB (20:18), dmsm2026_clone1.sql.gz 1,51 MB (20:30). Η βάση εξήχθη από το phpMyAdmin (Export, Custom, SQL, gzip, Add DROP TABLE: ναι (27/12/2026: 128 DROP TABLE IF EXISTS στο .sql.gz της 20/12, όσοι και οι πίνακες του clone1 τότε (128, βλ. 20/12), backup πλέον _obsolete)). Τα zip που δημιουργήθηκαν στον server σβήστηκαν μετά το κατέβασμα.
- Σύγκριση με το backup του edge: themes, uploads και υπόλοιπο wp-content έχουν ίδιο μέγεθος. Τα plugins έχουν 135 MB έναντι περίπου 127 MB (130.100 KB) στο edge. Ο φάκελος plugins του clone1 είχε ώρα τροποποίησης 7:26 μ.μ., μετά την κλωνοποίηση.
- Κατάσταση toggle llms.txt του Yoast στο clone1: δεν καταγράφηκε (το clone1 της 20/12 αντικαταστάθηκε στις 24/12, ισχύει η εγγραφή της 24/12). Δεν το ενεργοποίησα. Καμία ενημέρωση plugins.
- Η διαχείριση του λογαριασμού δεν ενημερώθηκε για τα ξένα αρχεία και το db.php.

## 24/12/2026
- Δημιουργία clone2. Το subdomain clone2.edge.dmsm2026.neuroverse.gr δεν υπήρχε, δημιουργήθηκε στο cPanel (Domains) με δικό του φάκελο. Πριν την κλωνοποίηση το HTTPS του έβγαζε 404 χωρίς προειδοποίηση πιστοποιητικού. Δεν υπήρχε παλιά βάση clone2.
- Κλωνοποίηση του edge με Softaculous. Τα αρχεία γράφτηκαν περίπου 12:14–12:15. Μήνυμα: «cloned successfully». Βάση: dmsm2026_clone2.
- Μεγέθη φακέλων (Disk Usage): clone2 763,38 MB, clone1 762,84 MB, edge 765,12 MB. Το συνολικό Disk Usage της αρχικής (9,21 GB) δεν είχε ανανεωθεί αμέσως μετά.
- Βάσεις στο phpMyAdmin (γραμμή Sum): edge 127 πίνακες, 45.486 γραμμές, 25,3 MiB. clone2 127 πίνακες, 45.503 γραμμές, 28,4 MiB. clone1 128 πίνακες, 45.873 γραμμές, 30,0 MiB. Ο επιπλέον πίνακας του clone1 είναι ο wp_imunify_bot_violations (plugin ασφαλείας του παρόχου). Τα cPanel MB της βάσης του edge (25,33) και των κλώνων (28,08 και 29,98) διαφέρουν, αλλά το περιεχόμενο του clone2 ταιριάζει με το edge.
- Έλεγχοι clone2: στη ρίζα δεν υπάρχουν τα ξένα αρχεία του edge, siteurl και home δείχνουν στο clone2, η αρχική ανοίγει και όλες οι εσωτερικές σελίδες που δοκιμάστηκαν βγάζουν 404 όπως στο edge.
- Εμφάνιση clone2 σε ιδιωτικό παράθυρο: σωστή. Στο F12 δεν υπάρχουν 404 σε αρχεία wpo-minify. Υπάρχουν μόνο τα αιτήματα του stats.wp.com που μπλοκάρει ο browser και ένα 404 σε διεύθυνση «undefined» (το ίδιο υπήρχε και στο clone1).
- Ευρετηρίαση clone2: πριν «index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1», όπως στο edge. Την αποθάρρυνση την ενεργοποίησα εγώ (Ρυθμίσεις → Ανάγνωση). Τώρα «noindex, nofollow», όπως στο clone1.
- Toggle llms.txt του Yoast στο clone2: ανενεργό. Δεν το ενεργοποίησα. Καμία ενημέρωση plugins.
- Backup clone2 πριν από οποιαδήποτε δοκιμή (τοπικά, εκτός repo, φάκελος clone2_backup_2026-12-24). Ώρες αρχείων στον υπολογιστή: clone2_wpcontent_other.zip 7,78 MB (14:14, το File Manager το ονόμασε προσωρινά backuply.zip), themes_clone2.zip 52,2 MB (14:16), plugins_clone2.zip 135 MB (14:18), uploads_clone2.zip 88,3 MB (14:19), clone2_root.zip 58,9 KB (14:21), dmsm2026_clone2.sql.gz 1,55 MB (14:23). Το υπόλοιπο wp-content περιέχει το wpo-cache, όπως στα backup του edge και του clone1. Cache: cache_clone2.zip, 279 KB (14:29) . Βάση: phpMyAdmin, Export, Custom, SQL, gzip, Add DROP TABLE: ναι (27/12/2026: 127 DROP TABLE IF EXISTS στο .sql.gz). Τα zip του server σβήστηκαν (27/12/2026: κανένα zip των backups στον φάκελο του clone2).
- Το zip των plugins του clone2 έχει το ίδιο μέγεθος με του clone1 (135 MB), έναντι περίπου 127 MB στο backup του edge της 19/12. Η διαφορά δεν είναι ειδική του clone1. Αιτία: άγνωστη.
- Πρόβλημα στο clone1: η αρχική δεν φορτώνει τα στυλ (σε ιδιωτικό παράθυρο), ενώ το edge και το clone2 φαίνονται σωστά. Το F12 δείχνει πολλά 404 σε αρχεία /wp-content/cache/wpo-minify/… (συμπιεσμένα CSS και JS του WP-Optimize). Δεν είναι 403, άρα δεν φταίει ο Imunify. Αιτία: άγνωστη. Το clone1 θα ξαναγίνει από το edge και το backup της 20/12 δεν ισχύει πια.
- Εκκρεμεί: νέο clone1 με έλεγχο εμφάνισης και backup, σύγκριση σάρωσης Semrush edge και clone, και αν το Semrush δεν μπλοκάρεται από το plugin ασφαλείας.

- Νέο clone1 (24/12). Το παλιό clone1 απεγκαταστάθηκε από το Softaculous (Uninstall: φάκελος, βάση, χρήστης βάσης). Η βάση και ο χρήστης dmsm2026_clone1 δεν υπήρχαν πια στο MySQL Databases. Ο φάκελος clone1.edge… έμεινε, με το wp-content/db.php (symlink) ως μοναδικό υπόλοιπο, και διαγράφηκε χειροκίνητα από το File Manager.
- Νέα κλωνοποίηση του edge με Softaculous στις 14:45. Μήνυμα: «cloned successfully». Βάση: dmsm2026_clone1.
- Έλεγχοι νέου clone1 (έγιναν αργότερα το ίδιο βράδυ, 21:40–22:00, χωρίς να έχει ανοιχτεί το WP Admin): στη ρίζα υπάρχουν τα αρχεία του WordPress και κανένα ξένο αρχείο του edge. Το wp-content δεν είχε φάκελο cache αμέσως μετά την κλωνοποίηση, ο φάκελος εμφανίστηκε μετά το πρώτο άνοιγμα της αρχικής. siteurl και home = https://clone1.edge.dmsm2026.neuroverse.gr. Η αρχική σε ιδιωτικό παράθυρο φαίνεται σωστά. Στο F12 δεν υπάρχει κανένα 404 σε wpo-minify (μόνο τα αιτήματα του stats.wp.com που μπλοκάρει ο browser, το 404 στο «undefined» και ένα μήνυμα του browser για αργό δίκτυο). Μία εσωτερική σελίδα βγάζει 404 όπως στο edge.
- Toggle llms.txt του Yoast στο clone1: ανενεργό. Δεν το ενεργοποίησα. Καμία ενημέρωση plugins.
- Ευρετηρίαση clone1: μετά την κλωνοποίηση ήταν «index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1», όπως στο edge. Ενεργοποίησα εγώ την αποθάρρυνση (Ρυθμίσεις → Ανάγνωση), τώρα «noindex, nofollow», όπως στο clone2.
- Βάση clone1 στο phpMyAdmin (Sum): 127 πίνακες, 45.648 γραμμές, 30,0 MiB. Edge 127 πίνακες, 45.486 γραμμές, 25,3 MiB. Clone2 127 πίνακες, 45.503 γραμμές, 28,4 MiB.
- Backup clone1 (τοπικά, εκτός repo, φάκελος clone1_backup_2026-12-24). Ώρες αρχείων στον υπολογιστή: clone1_wpcontent_other.zip 7,83 MB (22:19), themes_clone1.zip 52,2 MB (22:19), plugins_clone1.zip 135 MB (22:21), uploads_clone1.zip 88,3 MB (22:21), clone1_root.zip 58,9 KB (22:22), cache_clone1.zip 300 KB (22:40), dmsm2026_clone1.sql.gz 1,48 MB (22:38). Το πρώτο backup έγινε πριν την αποθάρρυνση ευρετηρίασης, γι' αυτό η βάση (πρώτη εκδοχή 1,31 MB) και το cache (πρώτη εκδοχή 276 KB) ξαναγράφτηκαν μετά. Βάση: phpMyAdmin, Export, Custom, SQL, gzip, Add DROP TABLE: ναι (27/12/2026: 127 DROP TABLE IF EXISTS στο .sql.gz). Τα zip του server σβήστηκαν (27/12/2026: κανένα zip των backups στον φάκελο του clone1). Το backup της 20/12 μετονομάστηκε σε clone1_backup_2026-12-20_obsolete
- Αλλαγή στο πρωτόκολλο που προτείνω: πριν από κάθε μετρημένη σειρά, έλεγχος ότι η αρχική φαίνεται σωστά σε ιδιωτικό παράθυρο και ότι το F12 δεν δείχνει 404 σε wpo-minify.
- Εκκρεμεί: σύγκριση σάρωσης Semrush edge και κλώνων (noindex, plugin ασφαλείας του παρόχου), έλεγχος των αυτόματων ενημερώσεων plugins στο edge (δεν έγινε), practice.

## 26/12/2026 — κλώνοι σε index, follow και νέα backups

- Settings → Reading: ξετσεκαρίστηκε το «Discourage search engines» σε clone1 και clone2.
  Purge μόνο του page cache (WP-Optimize), τίποτα στο Minify. Επίσκεψη αρχικής.
- Έλεγχος: blog_public = 1 στις βάσεις dmsm2026_clone1 και dmsm2026_clone2
  (SELECT στο phpMyAdmin). Ctrl+U και F12: clone1 ΟΚ, clone2 ΟΚ (27/12/2026: index, follow, κανένα 404 σε αρχεία wpo-minify).
- Νέα backups (ώρα, μέγεθος):
  clone1: wpcontent_other 8,03 MB (12:30), cache 283 KB (12:30), sql.gz 1,38 MB (12:31)
  clone2: wpcontent_other 8,03 MB (12:47), cache 310 KB (12:47), sql.gz 1,80 MB (12:48)
- Ξανακάνει: μόνο αυτά τα τρία. Τα παλιά πήγαν στο _old_noindex και σβήστηκαν.
  Τα zip του server σβήστηκαν με Skip the trash: ΝΑΙ. Έλεγχος 27/12/2026: στα clone1 και clone2 δεν υπάρχει κανένα zip των backups. Το μόνο .zip είναι το wp-content/themes/Divi_5.zip (αρχείο του θέματος, το άφησα). Add DROP TABLE: ΝΑΙ (127 DROP TABLE IF EXISTS σε καθένα από τα dmsm2026_clone1.sql.gz και dmsm2026_clone2.sql.gz του 24/12, όσοι και οι πίνακες).
- Παρατήρηση: το μέγεθος της βάσης του clone2 αυξήθηκε 16%, του clone1 μειώθηκε 7%. Αιτία άγνωστη.
- Το «Filter rows» του phpMyAdmin φιλτράρει μόνο τις 25 γραμμές της σελίδας. Για αναζήτηση χρησιμοποίησα SQL ή Search.

- Semrush: το project του edge έχει φτάσει το μηνιαίο όριο σελίδων («You've reached your
  monthly limit for crawled pages», 22/100). Δεν γίνεται crawl μέχρι το reset (το ότι είναι
  την 1/1/2027 είναι υπόθεση, δεν το έχω επιβεβαιώσει).
- Άλλαξα τις ρυθμίσεις του audit χωρίς να τρέξω crawl: scope clone1.edge.dmsm2026.neuroverse.gr,
  subdomains included: yes, schedule: Once (πριν ήταν εβδομαδιαίο, Δευτέρα), ώστε να μην
  ξεκινήσει αυτόματο crawl. Το όριο σελίδων δεν κατεβαίνει κάτω από 100. Εκκρεμεί: να
  ξαναδώ scope και schedule πριν από το επόμενο crawl.
- Έλεγχος http → https στο clone1: `curl -sI http://clone1.edge...` δίνει 200. Το http δεν
  ανακατευθύνεται. Το https που είδα στον browser ήταν αναβάθμιση του Chrome. Αφορά τη
  συνθήκη της F03. Το cPanel Force HTTPS Redirect είναι Off.
- Διερευνητικός υπολογισμός (εκτός repo, δεν έγινε commit): σταθμισμένο άθροισμα των 24 σειρών
  F01–F04 με τα minutes του καταλόγου (υποθέσεις) και βάρη 3/2/1, και με 1/1/1, 9/3/1, 3/2/0.
  Ενδεικτικά: η F01 πρώτη σε όλα τα σχήματα, η F04 πριν από την F02, η F02 και η F03 ισοβαθμούν
  στο 3/2/1. Ο υπολογισμός ανά σελίδα και όχι ανά είδος προβλήματος δίνει άλλο αποτέλεσμα.
  Δεν έχω αποφασίσει ακόμα τη μονάδα.
- Συζήτηση του σχεδίου practice (όχι απόφαση): ατομικά runs ανά διόρθωση σε γύρους και
  ζευγάρια διορθώσεων. Εκκρεμούν οι αποφάσεις για αριθμό γύρων, επαναλήψεις και ζευγάρια.

## 27/12/2026

- Export του audit της 7/12 από το Semrush (ήταν ακόμα το τρέχον audit, χωρίς νέο crawl).
  Το Semrush ονόμασε το αρχείο clone1.edge.dmsm2026.neuroverse.gr_mega_export_20261227.xlsx
  (domain του scope που είχα βάλει και ημερομηνία εξαγωγής).
- Πρώτο ingest με αυτό το όνομα: αποθηκεύτηκε ως semrush_2026-12-27 (λάθος, το ingest παίρνει
  την ημερομηνία από το όνομα). Αναιρέθηκε: DELETE των γραμμών από το audit.db και διαγραφή
  του semrush_2026-12-27_issues.csv. Μετονομασία σε
  edge.dmsm2026.neuroverse.gr_mega_export_20261207.xlsx και νέο ingest: audit
  semrush_2026-12-07, 30 γραμμές (το semrush_2026-10-04 έχει 28).
- Audit 7/12 στο ingest: 12 είδη προβλημάτων, 77 εμφανίσεις, 21 σελίδες. 4xx: 19 σελίδες.
  Broken internal links: 18 εμφανίσεις (1 σελίδα). Hreflang: 1. Uncached JS/CSS: 31 εμφανίσεις
  (1 σελίδα). No HSTS: 1 σελίδα. Missing meta description, Low word count, Low text to HTML,
  Sitemap not found, Llms.txt not found: 1 σελίδα το καθένα.
- Δύο είδη χωρίς σοβαρότητα στο severity_semrush.yaml: «Links with no anchor text»,
  «Nofollow attributes in internal links» (βγήκαν unknown). Εκκρεμεί: σοβαρότητα όπως τη δείχνει
  το Semrush. Το «Broken internal JavaScript and CSS files» (16 στις 9/11) δεν υπάρχει στο
  export της 7/12.
- `python src/checks.py --audit-id semrush_2026-12-07`:
  clone1: F01 0/19, F02 0/39, F03 0/1, F04 0/1.
  edge:   F01 0/19, F02 0/38, F03 0/1, F04 0/1.
  Ο κλώνος έχει την ίδια αρχική κατάσταση με το edge. Το Semrush έγραψε 31 για την F02, άρα το
  check του timer (38/39) δεν αναπαράγει το κριτήριο του Semrush. Αιτία άγνωστη.
- Audit id των URLs της F01 στο timer: semrush_2026-12-07. Είναι το πιο πρόσφατο audit πριν
  την κλωνοποίηση (20/12) και τα URLs του ελέγχθηκαν με το checks.py στις 27/12 (0/19 στο clone1 και στο
  edge). Το A3 παραμένει με βάση το 4/10 (απόφαση 7).
  Πρόσθεσα στο catalog/severity_semrush.yaml τα δύο είδη του audit 7/12 που είχαν άγνωστη σοβαρότητα, με βάση το Semrush > Site Audit > Issues: «Nofollow attributes in internal links» (warning) και «Links with no anchor text» (notice). Τα πλήθη στο Semrush (Errors 3, Warnings 6, Notices 3) ταιριάζουν με το yaml. Re-ingest του 7/12: 12 είδη, 77 εμφανίσεις, 21 σελίδες, κανένα «unknown» σε κανένα audit. Το «Broken internal JavaScript and CSS files» δεν προστέθηκε στο yaml, γιατί δεν εμφανίζεται στο 7/12.
  Εφάρμοσα το patch του timer (commit 5daff5b: single/pair runs, αρχείο states.csv, practice_schedule.py, analyze_practice.py). Δοκιμή 5 λεπτών στο clone1 χωρίς καμία αλλαγή στο site, με audit 7/12 και σειρά «model» (δοκιμαστικό, τα αρχεία διαγράφηκαν): και οι τέσσερις διορθώσεις έμειναν «ανοιχτές» σε όλο το διάστημα (F01 0/19, F02 0/39, F03 0/1, F04 0/1), όπως και στον έλεγχο με το checks.py το πρωί. Κανένα σφάλμα σύνδεσης ή 403/429. Στο run_info καταγράφηκε code=5daff5b και uncommitted_changes=no.
Ο γύρος ελέγχου του timer βγήκε ~27″ (11 γύροι, εύρος 25,5–30,8″), όχι 15″, επειδή ο έλεγχος της F02 κάνει 39 αιτήματα ανά γύρο. Η καθυστέρηση ανίχνευσης είναι άρα 0–27″ (μέσος όρος ~14″).
Δεν δοκιμάστηκε σε πραγματικό τρέξιμο η στιγμή «λύθηκε» (all_solved, side_effect_solved, broken_again). Θα επαληθευτεί στο πρώτο run.
- Πρώτη δοκιμή επαναφοράς στο clone1 (δοκιμή του μηχανισμού, όχι run του practice). Αρχική
  κατάσταση με checks.py: F01 0/19, F02 0/39, F03 0/1, F04 0/1. Το .htaccess στον server είχε
  ώρα τροποποίησης 25/12 01:00, αλλά ίδιο περιεχόμενο με του backup (έλεγχος byte προς byte, 281
  bytes). Περιέχει μόνο το μπλοκ του cPanel για την PHP (ea-php74) και κανέναν κανόνα rewrite
  ή μπλοκ WordPress.
- Δοκιμαστικές αλλαγές που δεν ανήκουν σε καμία διόρθωση (ώστε να μην πειράξω τα F01–F04 πριν
  γραφτούν οι προβλέψεις): στις Ρυθμίσεις → Ανάγνωση η τιμή των feeds από 10 σε 11 (βάση), και
  προσθήκη της γραμμής «# restore-test» στο .htaccess (281 → 295 bytes). Το checks.py έδειξε ίδια
  αρχική κατάσταση.
- Πρώτο import του dmsm2026_clone1.sql.gz (backup 26/12) στο phpMyAdmin, στη σωστή βάση
  (dmsm2026_clone1 στην κορυφή): σφάλμα #1062 Duplicate entry '0' for key 'PRIMARY' στο
  ALTER TABLE wp_options ADD PRIMARY KEY (option_id). Το import σταμάτησε και η βάση έμεινε
  μισή (τα keys του wp_options και των πινάκων μετά από αυτόν δεν μπήκαν. Το συμπέρασμα
  βγαίνει από τη δομή των dumps του phpMyAdmin και δεν το έλεγξα στη βάση).
- Έλεγχος των backups (τοπικά, ανάγνωση): στο dump του clone1 το wp_options έχει 821 γραμμές και
  καμία με option_id 0. Το ίδιο και στο dump του clone2 (0 γραμμές με option_id 0). Άρα το
  σφάλμα δεν προέρχεται από το αρχείο. Υπόθεση, μη επιβεβαιωμένη: το site έγραψε στο wp_options
  (cron, ανοιχτή σελίδα διαχείρισης, bots) ενώ ο πίνακας δεν είχε ακόμα AUTO_INCREMENT.
- Ανάκτηση: έκλεισα τα tabs του clone1, αντικατέστησα το .htaccess με ένα αρχείο μίας γραμμής
  «Require all denied» (20 bytes, CRLF) ώστε να μη φτάνουν αιτήματα στο site, και έκανα δεύτερο
  import του ίδιου αρχείου. Πέτυχε. Μετά ανέβασα ξανά το αρχικό .htaccess (281 bytes).
- Η αρχική βγήκε χωρίς στυλ και με δεκάδες 404 σε αρχεία wpo-minify (παλιά ονόματα με
  χρονοσφραγίδες 24/12). Με την παράμετρο ?x=1 φορτώνει με στυλ. Μετά το purge μόνο του page
  cache του WP-Optimize η αρχική φόρτωσε κανονικά, χωρίς 404, και το checks.py έδωσε ξανά
  F01 0/19, F02 0/39 (ίδια ονόματα αρχείων με πριν), F03 0/1, F04 0/1. Εικασία, μη επιβεβαιωμένη:
  τα μινιφαρισμένα αρχεία έλειπαν από τον δίσκο και το WP-Optimize τα ξαναδημιούργησε με τα ίδια
  ονόματα (που κρατά στη βάση) όταν τα ζήτησε μια σελίδα χωρίς cache.
- Παρατήρηση για τη μέθοδο: το checks.py στην F02 μετράει «λείπει το Cache-Control», άρα ένα
  αρχείο που δίνει 404 μετράει όπως ένα αρχείο χωρίς cache. Δεν ξεχωρίζει σπασμένο CSS. Η
  πύλη πριν από κάθε run θέλει και έλεγχο στον browser (F12, κανένα 404 σε wpo-minify).
- Επαλήθευση μετά την ανάκτηση (27/12/2026): .htaccess 281 bytes, τιμή feeds ξανά 10,
  «index, follow» στην αρχική. Ο clone1 είναι στην αρχική κατάσταση.
- 27/12/2026 ~17:41: κατά λάθος ανέβηκε το dmsm2026_clone1.sql.gz στον server (File Manager, φάκελος clone1, επιλογή "Overwrite existing files"). Διαγράφηκε με "Skip the trash and permanently delete" στις περίπου 17:4x. Δεν μπορώ να ελέγξω αν έγινε λήψη του αρχείου (δεν ελέγχω τα logs του κοινού server). Στο εξής τα .sql.gz φορτώνονται μόνο από το παράθυρο Import του phpMyAdmin, ποτέ στο File Manager.
- 27/12/2026: χρονομετρημένη επαναφορά clone1 (μία μέτρηση, δύο συνεδρίες ρολογιού): Βήμα 1 μπλοκάρισμα .htaccess 58,02 s· Βήματα 2–6: import 23,48 s, αρχικό .htaccess 47,57 s, έλεγχος αρχικής πριν το purge 33,31 s, purge page cache 1:10,30, τελικός έλεγχος 54,31 s (σύνολο 2–6: 3:49). Επαναφορά συνολικά ≈4:47. Στο Βήμα 4: αρχική με στυλ, 0 404 σε wpo-minify πριν το purge (ένα δείγμα, χωρίς συμπέρασμα· ξαναελέγχεται στη δεύτερη, συνεχόμενη μέτρηση). Μετά: checks.py F01 0/19, F02 0/39, F03 0/1, F04 0/1· .htaccess 281 bytes, feeds 10, index follow.

## 28/12/2026

- Αποφάσεις 17 και 18 στο decisions.md (ce5febe): οι εξαρτήσεις και οι επικαλύψεις
  προκύπτουν από τις μετρήσεις του practice, χωρίς προβλέψεις ζευγών· εξετάζονται και
  τα 6 ζεύγη των F01–F04 (ΠΡΟΤΑΣΗ: 3 γύροι ατομικών runs, 2 επαναλήψεις ανά σειρά ζεύγους).
- Πρόβλεψη practice (hypothesis) για τις F01–F04 στα docs/verification/F0x.md (06b7ed2),
  πριν από οποιοδήποτε run. Οι προβλέψεις του Semrush περιμένουν το re-audit.
- Σημείωση για το re-audit: το checks.py ζητά τις σελίδες με παράμετρο `_sfp`, που προσπερνά
  το page cache. Το check μπορεί να περάσει ενώ ο crawler του Semrush βλέπει ακόμα
  την παλιά αποθηκευμένη σελίδα.
- Έλεγχος http → https στο clone1 με curl (28/12/2026): http 200 χωρίς Location, https 200
  χωρίς σφάλμα πιστοποιητικού. Ο server δεν ανακατευθύνει, όπως και στις 26/12.

## Βιβλιογραφία (19 Αυγ – 26 Οκτ 2026)
- Αναζήτηση μόνο στο Scopus, φίλτρα: Article/Conference Paper, Computer Science, English, 2014–2026 (το 2014 ως αρχή για να καλύπτεται η σύγχρονη βιβλιογραφία του web performance και των εργαλείων audit). Το Google Scholar και η grey literature (τεκμηρίωση Google, web.dev) μπαίνουν χωριστά, στο φύλλο Other_sources, και δεν προσμετρούνται στα νούμερα του Scopus.
- Έξι νήματα: A (τεχνικοί παράγοντες SEO και ranking, ενημερωτικό), B (υπάρχοντα εργαλεία audit), C1 (προτεραιοποίηση διορθώσεων SEO), C2 (προτεραιοποίηση με εξαρτήσεις σε άλλους τομείς, δοκιμαστικό ώσπου να το επιβεβαιώσει ο επιβλέπων), D1 (πριν/μετά διορθώσεις σε επίπεδο site), D2 (σειρά και αλληλεπίδραση διορθώσεων).
- Αποτελέσματα με φίλτρα: A 18, B 11, C1 14 (37 χωρίς φίλτρα), C2 9 (11), D1 72 (104), D2 159 (v1 157 + v0 2). Σύνολο 283. Μετά από 12 διπλότυπα (C1 1, D1 2, D2 9) και 1 εγγραφή του B που λείπει από το export, 270 στο screening.
- A: 21 εγγραφές στο export της 19 Αυγ, 3 πριν το 2014 (Out_of_range_A), άρα 18. Το 18 προκύπτει από το export και δεν έχει επιβεβαιωθεί με νέο τρέξιμο.
- Screening των 270: 25 Include (A 6, B 4, C1 1, C2 3, D1 10, D2 1), 238 Exclude, 4 Maybe (όλα D1), 3 χωρίς κρίση (B).
- Έλεγχος full text (επιλεξιμότητα): 21 «Ελέγχθηκε» και 3 «Δεν ανακτήθηκε» (Kumar 2015, ICSME 2020, CDN Django). Στο B τα 4 Include έχουν διαβαστεί, αλλά δεν έχουν ακόμη σημειωθεί στο Excel.
- B: 4 Include (τα 4 εργαλεία audit), 3 Exclude, 3 χωρίς κρίση. Στο B λείπει 1 εγγραφή από τις 11 στο export.
- A: έλεγχος full text για Ziakis 2019, Saeed 2024, Cebeci & Diri 2026, Konopliannykova 2026 και Krrabaj 2017. Το Krrabaj βγήκε Exclude. Το «Improving E-Commerce Website Rank Using SEO» (2024) ανέβηκε από Exclude σε Include και εξάγεται στο D1. Το Kumar 2015 (hanging pages) δεν ανακτήθηκε (paywall Inderscience), κρίση μόνο από abstract.
- Έλεγχος εκδότη VFAST (Konopliannykova 2026 και Khalid 2024): εκκρεμεί. Και τα δύο είναι Include με πολύ χαμηλή εμπιστοσύνη (μεθοδολογικά κενά, ασαφής προέλευση δεδομένων).
- C1 (22 Οκτ), C2 (23 Οκτ), D1 (24 Οκτ) και D2 (24 Οκτ) έχουν γραφτεί και τρέξει. Το C2 είναι δοκιμαστικό.
- D2 v0 (στενό string): 2 εγγραφές, Zhukov 2025 (διπλότυπο του D1) και Karasawa 2026 (Exclude).
- Έχει τρέξει και ένα ανεπιβεβαίωτο string S1 (17 εγγραφές), εκτός screening και εκτός νημάτων.
- Εκκρεμότητες: στα A και B λείπει το string στο search log (μόνο ο αριθμός εγγραφών), για A, B και D2 λείπουν τα πλήθη χωρίς φίλτρα, η επιβεβαίωση των κριτηρίων C1, C2, D1 και της νέας ερευνητικής ερώτησης από τον επιβλέποντα, και η ενημέρωση του Include-only Excel και του κειμένου μεθοδολογίας με τα τελικά νούμερα.

## Seed του practice (28/12/2026)
- [ΑΠΟΦΑΣΗ] Seed = 7. Διαλέχτηκε πριν δω τους πίνακες και δεν αλλάζει.
- Ατομικά runs: `python src/practice_schedule.py --seed 7` (3 γύροι, 12 runs).
- Ζεύγη: `python src/practice_schedule.py --seed 7 --pairs` (2 επαναλήψεις, 24 runs).
- Σειρά: πρώτα τα ατομικά, μετά τα ζεύγη.
- Παρατήρηση: οι γύροι r2 και r3 των ατομικών βγήκαν ίδιοι (F01, F03, F04, F02). Είναι τυχαίο αποτέλεσμα του seed και δεν αλλάζει.

## Δοκιμή οδού της F02 στο clone1 (28/12/2026)
- Περίπου 19:06–19:14, μόνο στο clone1, χωρίς χρονόμετρο.
- Πριν: `curl -sI` στο smartslider.min.css έδωσε `Server: nginx`, χωρίς Cache-Control.
- Πρόσθεσα στο .htaccess του clone1 κανόνα Cache-Control (public, max-age=604800) για css και js.
- Μετά: το ίδιο αρχείο έδωσε `Cache-Control: public, max-age=604800`. Ο κανόνας φτάνει.
- Αναίρεση: έσβησα τις 5 γραμμές. .htaccess 281 bytes, curl χωρίς Cache-Control.
- `python src/checks.py --site https://clone1.edge.dmsm2026.neuroverse.gr`: F01 0/19, F02 0/39, F03 0/1, F04 0/1.
- Δεν δοκιμάστηκαν ξεχωριστά τα JS και τα αρχεία wpo-minify.

## Δοκιμή οδού της F03 στο clone1 (29/12/2026)
- Μόνο στο clone1, χωρίς χρονόμετρο, χωρίς άνοιγμα του clone1 στον browser.
- Πριν: `curl -sI https://clone1.edge.dmsm2026.neuroverse.gr/` χωρίς Strict-Transport-Security (`Server: nginx`).
- Πρόσθεσα στο .htaccess: `Header set Strict-Transport-Security "max-age=300"` (mod_headers).
- Μετά: το header εμφανίστηκε με max-age=300.
- Αναίρεση: έσβησα τις 3 γραμμές. .htaccess 281 bytes, curl χωρίς header.
- `python src/checks.py --site https://clone1.edge.dmsm2026.neuroverse.gr`: F01 0/19, F02 0/39, F03 0/1, F04 0/1.

## Πριν από τη σειρά practice (29/12/2026)
- Toggle llms.txt του Yoast (Settings > Site features): απενεργοποιημένο. Δεν ενεργοποιείται στις δοκιμές.
- Αυτόματες ενημερώσεις plugins: κλειστές.
- Seed = 7.
- Αρχική κατάσταση παραθύρων πριν από κάθε run: μία καρτέλα με cPanel File Manager στον φάκελο του κλώνου (κρυφά αρχεία ορατά, κανένα αρχείο ανοιχτό), Notepad με τα snippets, χρονόμετρο συμπληρωμένο χωρίς Start. Το clone1 δεν ανοίγει στον browser.

## Εξερευνητικό run της F01 στο clone1 (30/12/2026)
- Σειρά single, ετικέτα r1, F01, audit semrush_2026-12-07. Στο wp-admin: Ρυθμίσεις, Μόνιμοι σύνδεσμοι, Αποθήκευση αλλαγών, χωρίς αλλαγή δομής.
- Το χρονόμετρο έδειξε F01 18/19 και έμεινε εκεί: «όχι ακόμα: /sitemap.xml (404)». Σταμάτησε στις 04:48 του ρολογιού. Η F01 δεν λύθηκε από τον έλεγχο, άρα το run δεν μετράει ως r1 (εξερευνητικό). Οι F02, F03, F04 έμειναν ανοιχτές, όπως αναμενόταν.
- .htaccess μετά: 1.001 bytes. Το μπλοκ του cPanel για την PHP (αμετάβλητο) και το τυπικό μπλοκ του WordPress (BEGIN/END WordPress, RewriteBase /, RewriteRule . /index.php [L]). Κανένας άλλος κανόνας.
- Έλεγχοι με curl (μόνο ανάγνωση) στο clone1, μετά το run: `/sitemap.xml` 301 προς `/sitemap_index.xml`, `/sitemap_index.xml` 200, `/wp-sitemap.xml` 301 προς `/sitemap_index.xml`, `/robots.txt` 200 με «Sitemap: …/sitemap_index.xml» στο μπλοκ του Yoast. `/sitemap.xml?_sfp=123` και `/sitemap.xml?x=1`: 404.
- `python src/checks.py` μετά: F01 18/19 (όχι ακόμα: /sitemap.xml (404)), F02 0/39, F03 0/1, F04 0/1.
- Συμπέρασμα: το 404 οφείλεται στην παράμετρο _sfp του checks.py. Διόρθωση οργάνου: decisions.md, 25. Το run επαναλαμβάνεται ως r1 μετά την επαναφορά.
- Δεν ξέρω πότε ακριβώς έφτασε το 18/19 (δεν το σημείωσα). Υπάρχει στα αρχεία του χρονομέτρου.
- Διόρθωση της αρχικής κατάστασης παραθύρων (31/12/2026): πριν από κάθε run είναι ανοιχτές δύο καρτέλες: η αρχική του cPanel και το File Manager μέσα στον φάκελο του κλώνου (κρυφά αρχεία ορατά, κανένα αρχείο ανοιχτό). Έτσι ξεκίνησε και το F03 r1, χωρίς απόκλιση. Το wp-admin ανοίγει μέσα στο run και μετράει στον χρόνο.

## F01, single, r1, clone1 (31/12/2026)
- Πρώτη προσπάθεια: πάτησα Stop στο 04:17 του ρολογιού, μετά το πρώτο 19/19 και πριν το «ΛΥΘΗΚΕ». Δεν γράφτηκε all_solved, άρα δεν μετράει (decisions.md, 27). Τα αρχεία της πήγαν στο data/timings/_aborted/.
- Επανάληψη μετά από επαναφορά: αρχική κατάσταση δύο καρτέλες (cPanel αρχική και File Manager στον φάκελο του clone1). Μέθοδος: wp-admin, Ρυθμίσεις, Μόνιμοι σύνδεσμοι, Αποθήκευση αλλαγών, χωρίς αλλαγή δομής (decisions.md, 26).
- Αποτέλεσμα: F01 ΛΥΘΗΚΕ στα 03:36 (19/19, όλα 200). Ρολόι στο Stop 06:08: περίμενα μετά το «ΛΥΘΗΚΕ», δεν επηρεάζει τον χρόνο, που είναι το γεγονός all_solved. F02 0/39, F03 0/1, F04 0/1, καμία παρενέργεια.
- Ο τρόπος login στο wp-admin (autofill ή πληκτρολόγηση) δεν καταγράφηκε.
- Η εκτίμηση του καταλόγου ήταν 15 λεπτά. Μετρήθηκε 03:36 (ένα run, r1, εκτός βάσης).

## F02 r1 στο clone1 (31/12/2026), ακυρώθηκε
- Μετά την επαναφορά και το gate (F02 0/39 με απλά URLs) έγινε Start, και ο κανόνας της απόφασης 21 προστέθηκε στο .htaccess μέσω File Manager. Μέγεθος μετά: 406 bytes (αναμενόταν περίπου 409). Περιεχόμενο: 11 γραμμές, κανόνας ίδιος με την απόφαση 21.
- Το χρονόμετρο έμεινε 0/39 πάνω από 5 λεπτά. Stop χωρίς «ΛΥΘΗΚΕ», run ακυρωμένο.
- checks.py μετά: F02 0/39, «λείπει από 39» (πρώτα τρία wpo-minify). Διαγνωστικό μόνο ανάγνωσης: απλά URLs χωρίς Cache-Control, Server: nginx, Last-Modified του wpo-minify αρχείου 15:12:34 GMT. Με παράμετρο: `Cache-Control: public, max-age=604800`, και για wpo-minify και για wp-includes/blocks/paragraph/style.min.css.
- Παρακολούθηση των απλών URLs ξεκίνησε στις 18:17:20 και το header υπήρχε ήδη. Στις 17:35 δεν υπήρχε.
- Συμπέρασμα: ο κανόνας δουλεύει, το check έβλεπε παλιά αντίγραφα του nginx. Απόφαση 28 (check με παράμετρο). Το run επαναλαμβάνεται μετά την επαναφορά.
