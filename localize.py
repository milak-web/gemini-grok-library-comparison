"""Build Arabic presentation variants from the immutable English submissions."""
from pathlib import Path
import re,json

UI={
 'Library Manager':'إدارة المكتبة','FolioDesk — Library Borrowing & Catalog System':'مكتبة فوليو — نظام الفهرسة والإعارة','FolioDesk Library':'مكتبة فوليو','Primary sections':'أقسام المكتبة','Library summary':'ملخص المكتبة',
 'Catalog · Borrow · Return':'الفهرس · الاستعارة · الإرجاع','Catalog & Borrow':'الفهرس والاستعارة','Active Loans':'الإعارات النشطة','Admin Panel':'لوحة الإدارة','Catalog':'الفهرس','Admin Only':'للمدير فقط','Admin':'المدير',
 'Search by title, author, ISBN, or genre…':'ابحث بالعنوان أو المؤلف أو الرقم الدولي أو التصنيف…','Search by title, author, or ISBN...':'ابحث بالعنوان أو المؤلف أو الرقم الدولي…','Search books':'البحث عن الكتب','Filter by genre':'التصفية حسب التصنيف','Availability filter':'التصفية حسب التوفر',
 'All books':'جميع الكتب','All Genres':'جميع التصنيفات','All genres':'جميع التصنيفات','All loans':'جميع الإعارات','My loans':'إعاراتي','Out of Stock':'غير متوفر','Available Copies':'النسخ المتاحة','Total Titles':'عناوين الكتب','Checked Out':'الكتب المعارة','Overdue Loans':'الإعارات المتأخرة',
 'No books found':'لم يُعثر على كتب','Try adjusting your search or filters, or add books in the Admin panel.':'جرّب تغيير البحث أو عوامل التصفية، أو أضف كتبًا من لوحة الإدارة.','No borrowed books':'لا توجد كتب معارة','All books are currently available in the catalog.':'جميع الكتب متاحة حاليًا في الفهرس.','Currently Borrowed':'الكتب المعارة حاليًا',
 'You need an administrator account to manage the catalog.':'تحتاج إلى حساب مدير لإدارة الفهرس.','Manage Books':'إدارة الكتب','Manage Users':'إدارة المستخدمين','Add Book':'إضافة كتاب','Edit Book':'تعديل الكتاب','Save Book':'حفظ الكتاب','Delete Book':'حذف الكتاب',
 'Sign In':'تسجيل الدخول','Sign in':'تسجيل الدخول','Sign out':'تسجيل الخروج','Register':'إنشاء حساب','Create Account':'إنشاء الحساب','Username':'اسم المستخدم','Password':'كلمة المرور','Confirm Password':'تأكيد كلمة المرور','Full Name':'الاسم الكامل','Full name':'الاسم الكامل','Your full name':'اسمك الكامل',
 'Choose a username':'اختر اسم مستخدم','At least 4 characters':'أربعة أحرف على الأقل','Repeat password':'أعد كتابة كلمة المرور','Demo admin:':'حساب المدير التجريبي:',
 'Borrow Book':'استعارة كتاب','Return Book':'إرجاع الكتاب','Confirm Borrow':'تأكيد الاستعارة','Borrower Name':'اسم المستعير','Borrower name':'اسم المستعير','Loan Period (days)':'مدة الإعارة (بالأيام)','Loan Period (Days)':'مدة الإعارة (بالأيام)','Calculated Due Date':'تاريخ الإرجاع المحدد','Full name or member ID':'الاسم الكامل أو رقم العضوية',
 'Due date:':'تاريخ الإرجاع:','Due Date':'تاريخ الإرجاع','Cancel Edit':'إلغاء التعديل','Cancel':'إلغاء','Confirm Loan':'تأكيد الإعارة','Confirm':'تأكيد','Add New Book':'إضافة كتاب جديد','Add Book to Catalog':'إضافة الكتاب إلى الفهرس','Save Changes':'حفظ التغييرات','Reset Sample Data':'استعادة البيانات التجريبية',
 'Borrowed Books & Due Dates':'الكتب المعارة ومواعيد الإرجاع','Return books here to restore shelf availability':'أرجع الكتب من هنا لإتاحتها مجددًا للاستعارة','Manage Catalog Inventory':'إدارة مخزون الكتب','Copies (Avail / Total)':'النسخ (المتاح / الإجمالي)','Total Copies':'إجمالي النسخ','Shelf / Summary Notes':'ملاحظات الرف أو الملخص',
 'e.g., Designing Data-Intensive Applications':'مثال: تصميم تطبيقات البيانات','e.g., Martin Kleppmann':'مثال: مارتن كليبمان','e.g., Technology':'مثال: التقنية','e.g., 978-1449373320':'مثال: 978-1449373320','Optional notes, edition, or shelf location...':'ملاحظات اختيارية أو رقم الطبعة أو موضع الكتاب…','e.g. Fiction, Science, History':'مثال: الروايات، العلوم، التاريخ','Publication year':'سنة النشر','Book title':'عنوان الكتاب','Author name':'اسم المؤلف',
 'No matching books found. Try clearing your search or filters.':'لا توجد كتب مطابقة. جرّب مسح البحث أو عوامل التصفية.','No active loans right now.':'لا توجد إعارات نشطة حاليًا.','Catalog is empty. Add a book above.':'الفهرس فارغ. أضف كتابًا من النموذج أعلاه.','No Copies Available':'لا توجد نسخ متاحة','Checked Out':'معار','On Time':'ضمن الموعد','Due Soon':'اقترب موعد الإرجاع','Return active loans before deleting':'أرجع النسخ المعارة قبل الحذف',
 'Invalid username or password.':'اسم المستخدم أو كلمة المرور غير صحيحة.','Username must be at least 3 characters.':'يجب أن يتكون اسم المستخدم من ثلاثة أحرف على الأقل.','Username may only contain letters, numbers, and underscores.':'يسمح في اسم المستخدم بالأحرف الإنجليزية والأرقام والشرطة السفلية فقط.','Password must be at least 4 characters.':'يجب أن تتكون كلمة المرور من أربعة أحرف على الأقل.','Passwords do not match.':'كلمتا المرور غير متطابقتين.','That username is already taken.':'اسم المستخدم مستخدم بالفعل.',
 'Welcome back,':'مرحبًا بعودتك،','Account created. Welcome,':'تم إنشاء الحساب. مرحبًا،','Signed out':'تم تسجيل الخروج','No books on your account':'لا توجد كتب مسجلة على حسابك','You have not borrowed any books yet.':'لم تستعر أي كتاب بعد.','Only the borrower or an admin can return this':'يمكن للمستعير أو المدير فقط إرجاع هذا الكتاب','Please sign in to borrow a book':'سجّل الدخول لاستعارة كتاب','You can only return books you borrowed':'يمكنك إرجاع الكتب التي استعرتها فقط',
 'Book updated':'تم تحديث الكتاب','Book added':'تمت إضافة الكتاب','Book deleted':'تم حذف الكتاب','Remove User':'حذف مستخدم','User removed':'تم حذف المستخدم','Make admin':'تعيين مدير','Make member':'تعيين عضو','Sample library data restored':'تمت استعادة البيانات التجريبية',
 'Book':'الكتاب','Title':'العنوان','Author':'المؤلف','Borrower':'المستعير','Borrowed':'معار','Available':'متاح','Overdue':'متأخر','Actions':'الإجراءات','Action':'الإجراء','Status':'الحالة','Genre':'التصنيف','ISBN':'الرقم الدولي للكتاب','Name':'الاسم','Role':'الصلاحية','Year':'السنة','Edit':'تعديل','Delete':'حذف','Return':'إرجاع','Borrow':'استعارة','Remove':'حذف','You':'أنت','All':'الكل','Due':'الإرجاع','Total:':'الإجمالي:',
 '7 days':'٧ أيام','14 days':'١٤ يومًا','21 days':'٢١ يومًا','30 days':'٣٠ يومًا',
}
DATA={
 'To Kill a Mockingbird':'أن تقتل طائرًا محاكيًا','Harper Lee':'هاربر لي','George Orwell':'جورج أورويل','Pride and Prejudice':'كبرياء وتحامل','Jane Austen':'جين أوستن','The Great Gatsby':'غاتسبي العظيم','F. Scott Fitzgerald':'فرنسيس سكوت فيتزجيرالد','Sapiens':'العاقل','Yuval Noah Harari':'يوفال نوح هراري','A Brief History of Time':'تاريخ موجز للزمان','Stephen Hawking':'ستيفن هوكينغ','The Hobbit':'الهوبيت','J.R.R. Tolkien':'جون رونالد تولكين','Dune':'كثيب','Frank Herbert':'فرانك هربرت','The Catcher in the Rye':'الحارس في حقل الشوفان','J.D. Salinger':'جيروم ديفيد سالينجر','Atomic Habits':'العادات الذرية','James Clear':'جيمس كلير','The Alchemist':'الخيميائي','Paulo Coelho':'باولو كويلو','Educated':'متعلّمة','Tara Westover':'تارا ويستوفر','The Pragmatic Programmer':'المبرمج العملي','David Thomas & Andrew Hunt':'ديفيد توماس وأندرو هانت','Clean Architecture':'البنية النظيفة','Robert C. Martin':'روبرت سي مارتن','Piranesi':'بيرانيزي','Susanna Clarke':'سوزانا كلارك','The Silk Roads':'طرق الحرير','Peter Frankopan':'بيتر فرانكوبان','Thinking, Fast and Slow':'التفكير، بسرعة وببطء','Daniel Kahneman':'دانيال كانيمان',
 'Fiction':'روايات','Science Fiction':'خيال علمي','Romance':'رومانسية','History':'تاريخ','Science':'علوم','Fantasy':'فانتازيا','Self-Help':'تطوير الذات','Memoir':'سيرة ذاتية','Technology':'تقنية','Psychology':'علم النفس','Administrator':'مدير المكتبة',
 '20th Anniversary Edition · Aisle B2':'طبعة الذكرى العشرين · الرف ب٢','Software structure & boundaries · Aisle B2':'بنية البرمجيات وحدودها · الرف ب٢','Fantasy mystery · Aisle F1':'غموض وخيال · الرف ر١','World history · Aisle H4':'تاريخ العالم · الرف ت٤','Decision-making & cognitive biases · Aisle P3':'اتخاذ القرار والانحيازات المعرفية · الرف ن٣','Amina Al-Mansouri':'أمينة المنصوري','Tariq Benali':'طارق بن علي',
}
def replacements(text,table):
    for old,new in sorted(table.items(),key=lambda kv:len(kv[0]),reverse=True):
        text=re.sub(r'(?<![A-Za-z0-9_])'+re.escape(old)+r'(?![A-Za-z0-9_])',lambda _:new,text)
    return text

for model in ['gemini','grok']:
    source=Path(f'originals/{model}.html').read_text(encoding='utf-8')
    text=replacements(source,{**UI,**DATA})
    text=text.replace('>FD<','>ف<')
    text=text.replace('<html lang="en">','<html lang="ar" dir="rtl">')
    text=text.replace('toLocaleDateString(undefined,','toLocaleDateString("ar-LY",')
    for old,new in {
      '${av} of ${book.totalCopies} متاح':'${av} من ${book.totalCopies} متاحة',
      '${avail} of ${book.totalCopies} متاح':'${avail} من ${book.totalCopies} متاحة',
      '${book ? book.title : "book"}':'${book ? book.title : "الكتاب"}',
      'by ${escapeHTML(book.author)}':'بقلم ${escapeHTML(book.author)}',
      'Author: ${book.author} · ${availableCopies(book)} copy(ies) available':'المؤلف: ${book.author} · النسخ المتاحة: ${availableCopies(book)}',
      'المؤلف: ${book.author} · ${availableCopies(book)} copy(ies) available':'المؤلف: ${book.author} · النسخ المتاحة: ${availableCopies(book)}',
      'Checked out "${book.title}" to ${borrower}':'تمت إعارة «${book.title}» إلى ${borrower}',
      'Returned "${book ? book.title : "الكتاب"}"':'تم إرجاع «${book ? book.title : "الكتاب"}»',
      'Cannot set copies below ${activeCount} active loan(s).':'لا يمكن تقليل عدد النسخ عن ${activeCount} إعارات نشطة.',
      'Updated "${title}"':'تم تحديث «${title}»','Added "${title}" to catalog':'تمت إضافة «${title}» إلى الفهرس',
      'Removed "${book ? book.title : "الكتاب"}"':'تم حذف «${book ? book.title : "الكتاب"}»',
      'Mark "${book.title}" as returned?':'هل تريد تسجيل إرجاع «${book.title}»؟',
      'Permanently delete "${book.title}"?':'هل تريد حذف «${book.title}» نهائيًا؟',
      '"${book.title}" is currently borrowed. حذف it anyway?':'الكتاب «${book.title}» معار حاليًا. هل تريد حذفه رغم ذلك؟',
      'حذف account "${user.username}"? Their active loans will remain.':'هل تريد حذف الحساب «${user.username}»؟ ستبقى إعاراته النشطة.',
      '${user.name} is now an admin':'تم تعيين ${user.name} مديرًا','${user.name} is now a member':'تم تعيين ${user.name} عضوًا',
      '"${book.title}" borrowed successfully':'تمت استعارة «${book.title}» بنجاح','"${book.title}" returned':'تم إرجاع «${book.title}»',
      '${days}d left':'${days} يومًا متبقيًا',
      '${u.role}':'${u.role === "admin" ? "مدير" : "عضو"}',
      '</strong> total':'</strong> إجمالي','</strong> available':'</strong> متاح','</strong> borrowed':'</strong> معار','</strong> overdue':'</strong> متأخر','>Showing <strong>':'>المعروض <strong>',
    }.items():text=text.replace(old,new)
    # Translate recognized seed content from older saved sessions without touching IDs, loans, roles or credentials.
    data_json=json.dumps(DATA,ensure_ascii=False)
    helper='\nconst AR_SAMPLE_TEXT = '+data_json+';\nfunction arabicSampleRecord(record){ for(const field of ["title","author","genre","notes","name","borrower"]){ if(typeof record[field]==="string" && Object.hasOwn(AR_SAMPLE_TEXT,record[field])) record[field]=AR_SAMPLE_TEXT[record[field]]; } return record; }\n'
    text=text.replace('<script>','<script>'+helper,1)
    if model=='grok':
        text=text.replace('books = JSON.parse(raw);','books = JSON.parse(raw);\n      books.forEach(arabicSampleRecord);')
        text=text.replace('users = JSON.parse(raw);','users = JSON.parse(raw);\n      users.forEach(arabicSampleRecord);')
    else:
        text=text.replace('return parsed;','parsed.books.forEach(arabicSampleRecord);\n        parsed.loans.forEach(arabicSampleRecord);\n        return parsed;')
    css='''\n/* Arabic presentation: identifiers and borrowing rules are unchanged. */
html{direction:rtl}body,input,button,select,textarea,h1,h2,h3{font-family:Tahoma,Arial,sans-serif!important;letter-spacing:normal!important}th,td{text-align:start}.brand,.brand-title{letter-spacing:normal}.search-icon{left:auto;right:.85rem}.search-input{padding-inline-start:2.5rem;padding-inline-end:1rem}input[type="password"],input[autocomplete="username"],input[id*="isbn"]{direction:ltr;text-align:start}.actions{text-align:end}.auth-area{margin-left:0;margin-inline-start:auto}button,input,select,textarea{font-size:max(14px,1em)}.book-meta,.meta-tag{line-height:1.8}
'''
    text=text.replace('</style>',css+'</style>',1)
    text=text.replace('${escapeHTML(book.isbn || "—")}', '<bdi dir="ltr">${escapeHTML(book.isbn || "—")}</bdi>')
    text=text.replace('${escapeHtml(book.isbn)}', '<bdi dir="ltr">${escapeHtml(book.isbn)}</bdi>')
    text=text.replace('id="nav-admin" hidden>المدير', 'id="nav-admin" hidden>لوحة الإدارة')
    raw=Path(f'originals/{model}.html').read_bytes()
    if raw.count(b'\r\n') > raw.count(b'\n')//2:
        text=text.replace('\n','\r\n')
    Path(f'dist/{model}/index.html').write_bytes(text.encode('utf-8'))
print('Arabic app variants generated from preserved originals.')
