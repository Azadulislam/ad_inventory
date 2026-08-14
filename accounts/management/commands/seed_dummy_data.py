from decimal import Decimal

from django.core.management.base import BaseCommand

from accounts.models import Customer, CustomerCategory, CustomUser
from products.models import Category, Product
from inventory.models import Inventory, Invoice


CATEGORY_DATA = [
    {
        'name': 'Electronics',
        'description': 'Electronic devices and accessories',
    },
    {
        'name': 'Office Supplies',
        'description': 'Office stationery and equipment',
    },
    {
        'name': 'Furniture',
        'description': 'Office and home furniture',
    },
    {
        'name': 'Clothing',
        'description': 'Apparel and accessories',
    },
    {
        'name': 'Food & Beverages',
        'description': 'Groceries, snacks, and drinks',
    },
]

PRODUCT_DATA = [
    # Electronics
    {'sku': 'ELEC-001', 'name': 'Wireless Bluetooth Headphones', 'category': 'Electronics', 'price': 79.99, 'quantity': 120,
     'description': 'Noise-cancelling over-ear wireless headphones with 30h battery'},
    {'sku': 'ELEC-002', 'name': 'Mechanical Keyboard RGB', 'category': 'Electronics', 'price': 129.50, 'quantity': 75,
     'description': 'Tactile mechanical switches with per-key RGB lighting'},
    {'sku': 'ELEC-003', 'name': '4K Webcam 1080p', 'category': 'Electronics', 'price': 59.00, 'quantity': 50,
     'description': 'USB webcam with autofocus and microphone'},
    {'sku': 'ELEC-004', 'name': 'Portable Power Bank 20000mAh', 'category': 'Electronics', 'price': 45.00, 'quantity': 200,
     'description': 'Fast-charging power bank, USB-C PD compatible'},
    {'sku': 'ELEC-005', 'name': 'USB-C Hub Multiport', 'category': 'Electronics', 'price': 35.99, 'quantity': 90,
     'description': '7-in-1 hub: HDMI, USB 3.0, SD card, USB-C charging'},

    # Office Supplies
    {'sku': 'OFFC-001', 'name': 'Premium Copy Paper A4 (500 Sheets)', 'category': 'Office Supplies', 'price': 8.50, 'quantity': 500,
     'description': '80gsm bright white office paper'},
    {'sku': 'OFFC-002', 'name': 'Ballpoint Pens Pack (12 pcs)', 'category': 'Office Supplies', 'price': 5.99, 'quantity': 300,
     'description': 'Smooth writing blue ballpoint pens'},
    {'sku': 'OFFC-003', 'name': 'Sticky Notes Assorted Colors', 'category': 'Office Supplies', 'price': 4.25, 'quantity': 400,
     'description': '12 pads of 3x3 inch neon sticky notes'},
    {'sku': 'OFFC-004', 'name': 'Desk Organizer 5 Compartments', 'category': 'Office Supplies', 'price': 22.00, 'quantity': 60,
     'description': 'Mesh metal desk organizer with drawer'},

    # Furniture
    {'sku': 'FURN-001', 'name': 'Ergonomic Office Chair', 'category': 'Furniture', 'price': 299.00, 'quantity': 25,
     'description': 'Adjustable lumbar support, mesh back, armrests'},
    {'sku': 'FURN-002', 'name': 'Standing Desk 140x70cm', 'category': 'Furniture', 'price': 449.00, 'quantity': 15,
     'description': 'Electric height-adjustable standing desk'},
    {'sku': 'FURN-003', 'name': '2-Drawer File Cabinet', 'category': 'Furniture', 'price': 159.00, 'quantity': 40,
     'description': 'Metal cabinet with lock, fits A4 folders'},
    {'sku': 'FURN-004', 'name': 'Bookshelf 5-Tier', 'category': 'Furniture', 'price': 89.99, 'quantity': 30,
     'description': 'Wooden bookshelf 180cm height'},

    # Clothing
    {'sku': 'CLO-001', 'name': 'Cotton Polo Shirt', 'category': 'Clothing', 'price': 24.99, 'quantity': 150,
     'description': 'Classic polo, 100% cotton, available in 5 colors'},
    {'sku': 'CLO-002', 'name': 'Fleece Zip-up Hoodie', 'category': 'Clothing', 'price': 42.00, 'quantity': 80,
     'description': 'Soft fleece hoodie with kangaroo pocket'},
    {'sku': 'CLO-003', 'name': 'Slim Fit Chino Pants', 'category': 'Clothing', 'price': 59.50, 'quantity': 100,
     'description': 'Stretch cotton chino, flat front'},
    {'sku': 'CLO-004', 'name': 'Cap Adjustable Baseball', 'category': 'Clothing', 'price': 18.00, 'quantity': 200,
     'description': '6-panel cotton cap with logo embroidery'},

    # Food & Beverages
    {'sku': 'FOOD-001', 'name': 'Premium Coffee Beans 1kg', 'category': 'Food & Beverages', 'price': 28.50, 'quantity': 120,
     'description': 'Arabica medium roast whole beans'},
    {'sku': 'FOOD-002', 'name': 'Green Tea Box (100 bags)', 'category': 'Food & Beverages', 'price': 12.00, 'quantity': 180,
     'description': 'Organic Japanese sencha green tea'},
    {'sku': 'FOOD-003', 'name': 'Dark Chocolate 70% (pack of 6)', 'category': 'Food & Beverages', 'price': 15.99, 'quantity': 220,
     'description': 'Belgian dark chocolate, gluten-free'},
    {'sku': 'FOOD-004', 'name': 'Mixed Nuts Premium 500g', 'category': 'Food & Beverages', 'price': 19.75, 'quantity': 140,
     'description': 'Almonds, cashews, walnuts, pistachios mix'},
]


CUSTOMER_CATEGORY_DATA = [
    {
        'name': 'Retail Customer',
        'description': 'Individual walk-in or online shoppers',
        'is_active': True,
    },
    {
        'name': 'Wholesale Client',
        'description': 'Business customers ordering in bulk',
        'is_active': True,
    },
    {
        'name': 'VIP Customer',
        'description': 'High-value loyal customers',
        'is_active': True,
    },
    {
        'name': 'Corporate Client',
        'description': 'Companies and organizations',
        'is_active': True,
    },
    {
        'name': 'Seasonal',
        'description': 'Customers active during holiday or special campaigns',
        'is_active': True,
    },
]


CUSTOMER_DATA = [
    # Retail
    {'category': 'Retail Customer', 'first_name': 'Ali', 'last_name': 'Ahmadi', 'email': 'ali.ahmadi@example.com',
     'phone': '+989121234567', 'address': 'Valiasr St., Tehran', 'city': 'Tehran',
     'notes': 'Regular weekend shopper'},
    {'category': 'Retail Customer', 'first_name': 'Sara', 'last_name': 'Mohammadi', 'email': 'sara.m@example.com',
     'phone': '+989132345678', 'address': 'Enghelab Ave., Isfahan', 'city': 'Isfahan'},
    {'category': 'Retail Customer', 'first_name': 'Reza', 'last_name': 'Karimi', 'email': 'reza.k@example.com',
     'phone': '+989143456789', 'address': 'Chamran Blvd., Shiraz', 'city': 'Shiraz'},
    {'category': 'Retail Customer', 'first_name': 'Maryam', 'last_name': 'Hosseini',
     'phone': '+989154567890', 'city': 'Mashhad', 'notes': 'Prefers phone contact only'},
    {'category': 'Retail Customer', 'first_name': 'Hossein', 'last_name': 'Razavi', 'email': 'h.razavi@example.com',
     'city': 'Tabriz'},

    # Wholesale
    {'category': 'Wholesale Client', 'first_name': 'Mohsen', 'last_name': 'Salehi', 'company_name': 'Salehi Trading Co.',
     'email': 'mohsen@salehi-trade.ir', 'phone': '+982188776655',
     'address': 'Bazaar District, Unit 45, Tehran', 'city': 'Tehran',
     'notes': 'Orders every 2 weeks, expects NET-30'},
    {'category': 'Wholesale Client', 'first_name': 'Fatemeh', 'last_name': 'Zand', 'company_name': 'Zand Distribution',
     'email': 'fatemeh@zand-dist.ir', 'phone': '+983112223344',
     'city': 'Isfahan', 'notes': 'Handles 8 retail stores in Isfahan province'},

    # VIP
    {'category': 'VIP Customer', 'first_name': 'Kambiz', 'last_name': 'Dabiri', 'company_name': 'Dabiri Holdings',
     'email': 'k.dabiri@dabiri.com', 'phone': '+989120001122',
     'address': 'Lavasani Ave., Tehran', 'city': 'Tehran',
     'notes': 'Personal account handled by management; priority shipping always'},
    {'category': 'VIP Customer', 'first_name': 'Parisa', 'last_name': 'Nouri', 'email': 'parisa.nouri@example.com',
     'phone': '+989120112233', 'city': 'Kish Island',
     'notes': 'Buys gifts for executive team each quarter'},

    # Corporate
    {'category': 'Corporate Client', 'first_name': 'Behzad', 'last_name': 'Tavakoli', 'company_name': 'TehranTech Solutions',
     'email': 'procurement@tehrantech.ir', 'phone': '+982199887766',
     'address': 'Mirdamad Blvd., Tehran', 'city': 'Tehran',
     'notes': 'Annual IT procurement contract; requires PO'},
    {'category': 'Corporate Client', 'first_name': 'Shabnam', 'last_name': 'Pezeshkian', 'company_name': 'Pezeshkian Clinic',
     'email': 'office@pezeshkian-clinic.ir', 'phone': '+983117788990',
     'city': 'Isfahan', 'notes': 'Buys office and medical supplies monthly'},
    {'category': 'Corporate Client', 'first_name': 'Nima', 'last_name': 'Bayat', 'company_name': 'Bayat Architecture Studio',
     'email': 'n.bayat@bayatstudio.ir', 'city': 'Shiraz',
     'notes': 'Furniture orders for new offices'},

    # Seasonal
    {'category': 'Seasonal', 'first_name': 'Tara', 'last_name': 'Ansari', 'email': 'tara.ansari@example.com',
     'city': 'Kerman', 'notes': 'Active around Nowruz holidays'},
    {'category': 'Seasonal', 'first_name': 'Soroush', 'last_name': 'Farahani',
     'phone': '+989177889900', 'city': 'Ahvaz',
     'notes': 'Makes large orders in summer for his shop'},
]


class Command(BaseCommand):
    help = 'Seed database with dummy categories, products, customer categories, and customers.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--with-invoices',
            action='store_true',
            default=False,
            help='Also generate sample invoices with stock movements.',
        )
        parser.add_argument(
            '--fresh',
            action='store_true',
            default=False,
            help='Delete existing records before seeding (admin-only safe: CustomUser records are kept).',
        )

    def handle(self, *args, **options):
        with_invoices = options['with_invoices']
        fresh = options['fresh']

        admin_user = self._get_or_create_admin()

        if fresh:
            self.stdout.write(self.style.WARNING('Wiping existing seeded data (users untouched)...'))
            Invoice.objects.all().delete()
            Inventory.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
            Customer.objects.all().delete()
            CustomerCategory.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('  -> wiped.'))

        # --------------------------
        # 1. Product Categories
        # --------------------------
        cat_map = {}
        for cat in CATEGORY_DATA:
            obj, created = Category.objects.get_or_create(name=cat['name'], defaults=cat)
            cat_map[cat['name']] = obj
            tag = self.style.SUCCESS('created') if created else self.style.MIGRATE_LABEL('exists')
            self.stdout.write(f'  Category    :: {obj.name} -> {tag}')

        # --------------------------
        # 2. Products
        # --------------------------
        product_map = {}
        for p in PRODUCT_DATA:
            cat_name = p.pop('category')
            sku = p['sku']
            obj, created = Product.objects.get_or_create(
                sku=sku,
                defaults={
                    **p,
                    'category': cat_map[cat_name],
                    'created_by': admin_user,
                },
            )
            product_map[sku] = obj
            tag = self.style.SUCCESS('created') if created else self.style.MIGRATE_LABEL('exists')
            self.stdout.write(f'  Product     :: {obj.sku} | {obj.name} -> {tag}')

        # --------------------------
        # 3. Customer Categories
        # --------------------------
        cc_map = {}
        for cc in CUSTOMER_CATEGORY_DATA:
            obj, created = CustomerCategory.objects.get_or_create(name=cc['name'], defaults=cc)
            cc_map[cc['name']] = obj
            tag = self.style.SUCCESS('created') if created else self.style.MIGRATE_LABEL('exists')
            self.stdout.write(f'  Cust. Cat.  :: {obj.name} -> {tag}')

        # --------------------------
        # 4. Customers
        # --------------------------
        customers = []
        for c in CUSTOMER_DATA:
            cat_name = c.pop('category')
            email_value = c.get('email') or None
            # Use email where possible as uniqueness hint, otherwise first/last/phone
            lookup = {}
            if email_value:
                lookup['email'] = email_value
            elif c.get('phone'):
                lookup['phone'] = c['phone']
            else:
                lookup['first_name'] = c['first_name']
                lookup['last_name'] = c.get('last_name', '')
            obj, created = Customer.objects.get_or_create(
                **lookup,
                defaults={
                    **c,
                    'category': cc_map[cat_name],
                    'created_by': admin_user,
                },
            )
            if not created:
                for key, value in c.items():
                    setattr(obj, key, value)
                if not obj.category:
                    obj.category = cc_map[cat_name]
                obj.save()
            customers.append(obj)
            tag = self.style.SUCCESS('created') if created else self.style.MIGRATE_LABEL('exists/updated')
            self.stdout.write(f'  Customer    :: {obj} -> {tag}')

        # --------------------------
        # 5. Optional Invoices
        # --------------------------
        if with_invoices:
            invoice_count = 0
            skus = list(product_map.keys())
            for idx, customer in enumerate(customers):
                import random
                n_invoices = random.randint(1, 4)
                for _ in range(n_invoices):
                    sku = random.choice(skus)
                    product = product_map[sku]
                    qty = random.randint(1, min(15, max(1, product.quantity // 3) or 1))
                    price = float(product.price) * random.choice([1.0, 1.0, 0.98, 1.02])
                    if product.quantity < qty:
                        refill = qty + 10
                        product.quantity += refill
                        product.save()
                        Inventory.objects.create(
                            product=product,
                            movement_type='IN',
                            quantity=refill,
                            reference='Demo refill',
                            notes='Auto-refill during demo seeding',
                            created_by=admin_user,
                        )
                    invoice = Invoice.objects.create(
                        customer=customer,
                        product=product,
                        created_by=admin_user,
                        quantity=qty,
                        unit_price=Decimal(str(round(price, 2))),
                        notes=f'Sample invoice #{idx}',
                    )
                    product.quantity -= qty
                    product.save()
                    Inventory.objects.create(
                        product=product,
                        movement_type='OUT',
                        quantity=qty,
                        reference=f'Invoice #{invoice.id}',
                        notes=f'Stock deducted for sale to {customer}',
                        created_by=admin_user,
                    )
                    invoice_count += 1
            self.stdout.write(self.style.SUCCESS(f'Invoices    :: {invoice_count} sample invoices created.'))

        # --------------------------
        # Summary
        # --------------------------
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Seed complete. Summary:'))
        self.stdout.write(f'  Product Categories  : {Category.objects.count()}')
        self.stdout.write(f'  Products            : {Product.objects.count()}')
        self.stdout.write(f'  Customer Categories : {CustomerCategory.objects.count()}')
        self.stdout.write(f'  Customers           : {Customer.objects.count()}')
        self.stdout.write(f'  Invoices            : {Invoice.objects.count()}')
        self.stdout.write(f'  Inventory moves     : {Inventory.objects.count()}')

    def _get_or_create_admin(self):
        email = 'admin@example.com'
        user, created = CustomUser.objects.get_or_create(
            email=email,
            defaults={
                'username': 'admin',
                'first_name': 'System',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
                'is_active': True,
            },
        )
        if created:
            user.set_password('admin12345')
            user.save()
            self.stdout.write(self.style.SUCCESS(f'Created demo admin: {email} / admin12345'))
        return user
