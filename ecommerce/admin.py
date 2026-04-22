from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse, path
from django.utils.translation import gettext_lazy as _
from django.utils.safestring import mark_safe
from unfold.admin import ModelAdmin, TabularInline
from unfold.contrib.forms.widgets import WysiwygWidget
from unfold.contrib.filters.admin import (
    RangeDateFilter,
    RangeDateTimeFilter,
    RangeNumericFilter,
)
from unfold.decorators import display
from django import forms
from .models import (
    Category, Product, Cart, CartItem, Order, OrderItem, 
    Coupon, Promotion, HeroSlider, SearchQuery, StoreSettings, SpecialOffer, ContactMessage
)


# Product Form
class ProductAdminForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'
        widgets = {
            'description': WysiwygWidget(),
        }


# Dashboard callback function
def dashboard_callback(request, context):
    from django.db.models import Sum, Count
    from django.utils import timezone
    from datetime import timedelta
    import json
    
    total_products = Product.objects.filter(is_active=True).count()
    total_orders = Order.objects.count()
    total_revenue = Order.objects.filter(
        status__in=['confirmed', 'shipped', 'delivered']
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    week_ago = timezone.now() - timedelta(days=7)
    recent_orders = Order.objects.filter(created_at__gte=week_ago).count()
    new_orders = Order.objects.filter(is_viewed=False).count()
    low_stock_products = Product.objects.filter(stock__lte=10, is_active=True).count()
    pending_orders = Order.objects.filter(status='pending').count()
    
    month_ago = timezone.now() - timedelta(days=30)
    top_products = OrderItem.objects.filter(
        order__created_at__gte=month_ago,
        order__status__in=['confirmed', 'shipped', 'delivered']
    ).values('product__name').annotate(
        total_sold=Sum('quantity')
    ).order_by('-total_sold')[:5]
    
    recent_searches = SearchQuery.objects.order_by('-last_searched')[:10]
    
    sales_data = []
    labels = []
    for i in range(6, -1, -1):
        date = timezone.now() - timedelta(days=i)
        day_sales = Order.objects.filter(
            created_at__date=date.date(),
            status__in=['confirmed', 'shipped', 'delivered']
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        sales_data.append(float(day_sales))
        labels.append(date.strftime('%m/%d'))
    
    order_status_data = []
    order_status_labels = []
    statuses = ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled']
    for status in statuses:
        count = Order.objects.filter(status=status).count()
        if count > 0:
            order_status_data.append(count)
            order_status_labels.append(status.title())
    
    category_sales = OrderItem.objects.filter(
        order__created_at__gte=month_ago,
        order__status__in=['confirmed', 'shipped', 'delivered']
    ).values('product__category__name').annotate(
        total_sales=Sum('quantity')
    ).order_by('-total_sales')[:5]
    
    category_labels = [item['product__category__name'] or 'Uncategorized' for item in category_sales]
    category_data = [item['total_sales'] for item in category_sales]
    
    monthly_revenue_data = []
    monthly_labels = []
    for i in range(5, -1, -1):
        date = timezone.now() - timedelta(days=30*i)
        month_revenue = Order.objects.filter(
            created_at__month=date.month,
            created_at__year=date.year,
            status__in=['confirmed', 'shipped', 'delivered']
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        monthly_revenue_data.append(float(month_revenue))
        monthly_labels.append(date.strftime('%b %Y'))
    
    context.update({
        "total_products": total_products,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "recent_orders": recent_orders,
        "new_orders": new_orders,
        "low_stock_products": low_stock_products,
        "pending_orders": pending_orders,
        "top_products": top_products,
        "recent_searches": recent_searches,
        "sales_chart_data": json.dumps(sales_data),
        "sales_chart_labels": json.dumps(labels),
        "order_status_data": json.dumps(order_status_data),
        "order_status_labels": json.dumps(order_status_labels),
        "category_chart_data": json.dumps(category_data),
        "category_chart_labels": json.dumps(category_labels),
        "monthly_revenue_data": json.dumps(monthly_revenue_data),
        "monthly_revenue_labels": json.dumps(monthly_labels),
    })
    return context


# Inline admins
class CartItemInline(TabularInline):
    model = CartItem
    extra = 0


class OrderItemInline(TabularInline):
    model = OrderItem
    extra = 1
    fields = ['product', 'quantity', 'price']
    autocomplete_fields = ['product']
    
    def get_readonly_fields(self, request, obj=None):
        if obj and obj.status in ['delivered', 'cancelled']:
            return ['product', 'quantity', 'price']
        return []


# Custom filter for new/unviewed orders
class ViewedFilter(admin.SimpleListFilter):
    title = 'View Status'
    parameter_name = 'viewed'

    def lookups(self, request, model_admin):
        return (
            ('new', 'ЁЯФ┤ ржирждрзБржи ржЕрж░рзНржбрж╛рж░ (New Orders)'),
            ('viewed', 'тЬЕ ржжрзЗржЦрж╛ рж╣ржпрж╝рзЗржЫрзЗ (Viewed)'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'new':
            return queryset.filter(is_viewed=False)
        if self.value() == 'viewed':
            return queryset.filter(is_viewed=True)


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ['name', 'slug', 'display_image', 'serial', 'is_active', 'product_count']
    list_editable = ['serial', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['serial', 'name']
    search_fields = ['name', 'meta_title', 'meta_description']
    list_filter = ['is_active']
    
    fieldsets = (
        (_('ЁЯУБ Basic Information'), {
            'fields': (
                ('name', 'slug'),
                ('serial', 'is_active'),
                'image',
            ),
            'classes': ['tab'],
        }),
        (_('ЁЯФН SEO Settings'), {
            'fields': (
                'meta_title',
                'meta_description',
                'meta_keywords',
            ),
            'classes': ['tab'],
        }),
        (_('ЁЯУ▒ Social Media'), {
            'fields': (
                'og_title',
                'og_description',
                'og_image',
            ),
            'classes': ['tab'],
        }),
    )
    
    @display(description="Image", label=True)
    def display_image(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 4px;" />',
                obj.image.url
            )
        return "No image"
    
    @display(description="Products", label=True)
    def product_count(self, obj):
        count = obj.product_set.count()
        if count > 0:
            url = reverse('admin:ecommerce_product_changelist') + f'?category__id__exact={obj.id}'
            return format_html('<a href="{}">{} products</a>', url, count)
        return "0 products"


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    form = ProductAdminForm
    list_display = ['display_image', 'name', 'display_order', 'category', 'display_price', 'stock_status', 'is_active', 'created_at']
    list_filter = [
        'category', 
        'is_active', 
        ('created_at', RangeDateTimeFilter),
        'brand',
        ('stock', RangeNumericFilter),
        ('price', RangeNumericFilter),
    ]
    search_fields = ['name', 'description', 'meta_keywords', 'brand', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['is_active']
    date_hierarchy = 'created_at'
    list_per_page = 25
    
    fieldsets = (
        (_('ЁЯУж Basic Information'), {
            'fields': (
                ('name', 'slug'),
                ('category', 'display_order'),
                'description',
                'short_description',
                'image',
            ),
            'classes': ['tab'],
        }),
        (_('ЁЯТ░ Pricing & Stock'), {
            'fields': (
                ('price', 'discount_price'),
                ('stock', 'is_active'),
            ),
            'classes': ['tab'],
        }),
        (_('ЁЯУЛ Product Details'), {
            'fields': (
                ('brand', 'model_number'),
                ('weight', 'dimensions'),
                'features',
            ),
            'classes': ['tab'],
        }),
        (_('ЁЯФН SEO Settings'), {
            'fields': (
                'meta_title',
                'meta_description',
                'meta_keywords',
            ),
            'classes': ['tab'],
        }),
        (_('ЁЯУ▒ Social Media'), {
            'fields': (
                'og_title',
                'og_description',
                'og_image',
            ),
            'classes': ['tab'],
        }),
    )
    
    @display(description="Image", label=True)
    def display_image(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 60px; height: 60px; object-fit: cover; border-radius: 8px;" />',
                obj.image.url
            )
        return "No image"
    
    @display(description="Price", label=True)
    def display_price(self, obj):
        if obj.is_on_sale:
            return format_html(
                '<span style="color: #ef4444; font-weight: bold;">рз│{}</span><br>'
                '<span style="color: #6b7280; text-decoration: line-through; font-size: 12px;">рз│{}</span>',
                obj.discount_price, obj.price
            )
        return format_html('<span style="font-weight: bold;">рз│{}</span>', obj.price)
    
    @display(description="Stock", label=True)
    def stock_status(self, obj):
        if obj.stock == 0:
            return format_html('<span style="color: #ef4444; font-weight: bold;">Out of Stock</span>')
        elif obj.stock <= 10:
            return format_html('<span style="color: #f59e0b; font-weight: bold;">{} (Low)</span>', obj.stock)
        else:
            return format_html('<span style="color: #10b981; font-weight: bold;">{}</span>', obj.stock)


@admin.register(HeroSlider)
class HeroSliderAdmin(ModelAdmin):
    list_display = ['title', 'display_image', 'serial', 'is_active']
    list_editable = ['serial', 'is_active']
    ordering = ['serial']
    
    @display(description="Image", label=True)
    def display_image(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 80px; height: 40px; object-fit: cover; border-radius: 4px;" />',
                obj.image.url
            )
        return "No image"


@admin.register(Promotion)
class PromotionAdmin(ModelAdmin):
    list_display = ['title', 'display_image', 'serial', 'start_date', 'end_date', 'is_active']
    list_filter = ['is_active', ('start_date', RangeDateFilter), ('end_date', RangeDateFilter)]
    list_editable = ['serial', 'is_active']
    ordering = ['serial', '-start_date']
    
    @display(description="Image", label=True)
    def display_image(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 60px; height: 40px; object-fit: cover; border-radius: 4px;" />',
                obj.image.url
            )
        return "No image"


@admin.register(Coupon)
class CouponAdmin(ModelAdmin):
    list_display = ['code', 'discount_display', 'validity_period', 'usage_stats', 'is_active']
    list_filter = [
        'discount_type', 
        'is_active', 
        ('valid_from', RangeDateFilter), 
        ('valid_to', RangeDateFilter),
        ('minimum_amount', RangeNumericFilter),
    ]
    search_fields = ['code', 'description']
    list_editable = ['is_active']
    
    @display(description="Discount", label=True)
    def discount_display(self, obj):
        if obj.discount_type == 'percentage':
            return format_html('<span style="color: #10b981; font-weight: bold;">{}%</span>', obj.discount_value)
        else:
            return format_html('<span style="color: #10b981; font-weight: bold;">рз│{}</span>', obj.discount_value)
    
    @display(description="Validity", label=True)
    def validity_period(self, obj):
        return format_html(
            '<small>{}<br>to<br>{}</small>',
            obj.valid_from.strftime('%d %b %Y'),
            obj.valid_to.strftime('%d %b %Y')
        )
    
    @display(description="Usage", label=True)
    def usage_stats(self, obj):
        if obj.usage_limit:
            percentage = (obj.used_count / obj.usage_limit) * 100
            color = '#ef4444' if percentage > 80 else '#f59e0b' if percentage > 50 else '#10b981'
            return format_html(
                '<span style="color: {};">{}/{}</span>',
                color, obj.used_count, obj.usage_limit
            )
        return format_html('<span>{} times</span>', obj.used_count)
class OrderAdminForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = '__all__'
        widgets = {
            'address': forms.TextInput(attrs={
                'class': 'border rounded p-2 w-full',  # Tailwind styling
                'placeholder': 'Enter address',
            }),
            'special_instructions': forms.TextInput(attrs={
                'class': 'border rounded p-2 w-full',  # Tailwind styling
                'placeholder': 'Enter special instructions',
            }),
        }
@admin.register(Order)
class OrderAdmin(ModelAdmin):
    form = OrderAdminForm  
    
    change_form_template = 'admin/ecommerce/order/change_form.html'
    list_display = ['order_number', 'new_badge', 'customer_info', 'total_amount', 'status_display', 'created_at']
    list_filter = [
        ViewedFilter,
        'status', 
        ('created_at', RangeDateTimeFilter),
        ('total_amount', RangeNumericFilter),
    ]
    search_fields = ['order_number', 'full_name', 'email', 'phone']
    readonly_fields = ['order_number', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    inlines = [OrderItemInline]
    actions = ['mark_as_viewed', 'mark_as_unviewed']
    
    fieldsets = (
        (_('✅ Required'), {
            'fields': (
                ('order_number', 'status', 'delivery_location', 'delivery_charge'),  # 4 per row
                ('full_name', 'phone', 'email', 'manual_discount'),                   # 4 per row
                ('coupon_discount', 'total_amount', 'coupon_code',),                   # 3 in a row
                ('address', 'special_instructions'),                                    # 2 in a row
            ),
            'classes': ['tab', 'unfold-fieldset'],  
        }),
        (_('ℹ️ Optional'), {
            'fields': (
                ('created_at', 'updated_at'),
            ),
            'classes': ['tab'],
        }),
    )
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<path:object_id>/invoice/', 
                 self.admin_site.admin_view(self.invoice_view), 
                 name='order_invoice'),
            path('get-product-price/<int:product_id>/',
                 self.admin_site.admin_view(self.get_product_price),
                 name='get_product_price'),
            path('validate-coupon/',
                 self.admin_site.admin_view(self.validate_coupon),
                 name='validate_coupon'),
        ]
        return custom_urls + urls
    
    def get_product_price(self, request, product_id):
        """API endpoint to get product price for auto-fill"""
        from django.http import JsonResponse
        try:
            product = Product.objects.get(pk=product_id)
            price = product.discount_price if product.is_on_sale else product.price
            return JsonResponse({
                'success': True,
                'price': str(price),
                'name': product.name,
                'stock': product.stock
            })
        except Product.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Product not found'})
    
    def validate_coupon(self, request):
        """API endpoint to validate coupon code"""
        from django.http import JsonResponse
        from decimal import Decimal
        
        code = request.GET.get('code', '').strip().upper()
        subtotal = Decimal(request.GET.get('subtotal', '0'))
        
        if not code:
            return JsonResponse({'success': False, 'error': 'Coupon code is required'})
        
        try:
            coupon = Coupon.objects.get(code=code)
            
            if not coupon.is_valid():
                return JsonResponse({'success': False, 'error': 'This coupon is expired or inactive'})
            
            if subtotal < coupon.minimum_amount:
                return JsonResponse({
                    'success': False, 
                    'error': f'Minimum order amount is ৳{coupon.minimum_amount}'
                })
            
            discount = coupon.calculate_discount(subtotal)
            
            return JsonResponse({
                'success': True,
                'code': code,
                'discount_type': coupon.discount_type,
                'discount_value': str(coupon.discount_value),
                'discount_amount': str(discount),
                'label': f"{coupon.discount_value}% off" if coupon.discount_type == 'percentage' else f"৳{coupon.discount_value} off"
            })
            
        except Coupon.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Invalid coupon code'})
    
    def invoice_view(self, request, object_id):
        from .views import order_invoice
        return order_invoice(request, object_id)
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.order_by('is_viewed', '-created_at')
    
    def change_view(self, request, object_id, form_url='', extra_context=None):
        """Mark order as viewed when admin opens it"""
        obj = self.get_object(request, object_id)
        if obj and not obj.is_viewed:
            obj.is_viewed = True
            obj.save(update_fields=['is_viewed'])
        
        # Pass delivery charges from StoreSettings to template
        extra_context = extra_context or {}
        try:
            store_settings = StoreSettings.objects.first()
            if store_settings:
                extra_context['delivery_charge_inside_dhaka'] = float(store_settings.delivery_charge_inside_dhaka)
                extra_context['delivery_charge_outside_dhaka'] = float(store_settings.delivery_charge_outside_dhaka)
        except:
            extra_context['delivery_charge_inside_dhaka'] = 70.00
            extra_context['delivery_charge_outside_dhaka'] = 130.00
        
        return super().change_view(request, object_id, form_url, extra_context)
    
    def add_view(self, request, form_url='', extra_context=None):
        """Pass delivery charges to add form"""
        extra_context = extra_context or {}
        try:
            store_settings = StoreSettings.objects.first()
            if store_settings:
                extra_context['delivery_charge_inside_dhaka'] = float(store_settings.delivery_charge_inside_dhaka)
                extra_context['delivery_charge_outside_dhaka'] = float(store_settings.delivery_charge_outside_dhaka)
        except:
            extra_context['delivery_charge_inside_dhaka'] = 70.00
            extra_context['delivery_charge_outside_dhaka'] = 130.00
        
        return super().add_view(request, form_url, extra_context)
    
    @display(description="New", label=True)
    def new_badge(self, obj):
        if not obj.is_viewed:
            return format_html('<span style="background: #ef4444; color: white; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: bold;">NEW</span>')
        return ""
    
    @display(description="Customer", label=True)
    def customer_info(self, obj):
        return format_html(
            '<strong>{}</strong><br><span style="color: #6b7280; font-size: 12px;">{}</span>',
            obj.full_name, obj.phone
        )
    
    @display(description="Status", label=True)
    def status_display(self, obj):
        colors = {
            'pending': '#f59e0b',
            'processing': '#3b82f6',
            'shipped': '#8b5cf6',
            'delivered': '#10b981',
            'cancelled': '#ef4444',
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 600;">{}</span>',
            color, obj.get_status_display()
        )
    
    def save_model(self, request, obj, form, change):
        from decimal import Decimal
        import uuid
        
        if not obj.pk:
            try:
                obj.order_number = Order.generate_order_number()
            except Exception:
                obj.order_number = str(uuid.uuid4())[:20].upper()
        
        try:
            store_settings = StoreSettings.objects.first()
        except:
            class TempSettings:
                delivery_charge_inside_dhaka = 60
                delivery_charge_outside_dhaka = 130
            store_settings = TempSettings()
        
        # Auto set delivery charge from StoreSettings
        if obj.delivery_location == 'inside_dhaka':
            obj.delivery_charge = store_settings.delivery_charge_inside_dhaka
        else:
            obj.delivery_charge = store_settings.delivery_charge_outside_dhaka
        
        super().save_model(request, obj, form, change)
        
        subtotal = Decimal('0')
        if obj.pk:
            for item in obj.items.all():
                if not item.price:
                    if item.product.is_on_sale:
                        item.price = item.product.discount_price
                    else:
                        item.price = item.product.price
                    item.save(update_fields=['price'])
                subtotal += Decimal(str(item.price)) * item.quantity
        
        # Calculate total with discounts
        total_discount = Decimal(str(obj.manual_discount or 0)) + Decimal(str(obj.coupon_discount or 0))
        obj.total_amount = max(Decimal('0'), subtotal - total_discount + Decimal(str(obj.delivery_charge)))
        obj.save(update_fields=['total_amount', 'delivery_charge'])
    
    def save_formset(self, request, form, formset, change):
        from decimal import Decimal
        
        instances = formset.save(commit=False)
        
        for instance in instances:
            if not instance.price and instance.product:
                if instance.product.is_on_sale:
                    instance.price = instance.product.discount_price
                else:
                    instance.price = instance.product.price
            instance.save()
        
        for obj in formset.deleted_objects:
            obj.delete()
        
        formset.save_m2m()
        
        if form.instance.pk:
            order = form.instance
            
            try:
                store_settings = StoreSettings.objects.first()
            except:
                class TempSettings:
                    delivery_charge_inside_dhaka = 60
                    delivery_charge_outside_dhaka = 130
                store_settings = TempSettings()
            
            if order.delivery_location == 'inside_dhaka':
                order.delivery_charge = store_settings.delivery_charge_inside_dhaka
            else:
                order.delivery_charge = store_settings.delivery_charge_outside_dhaka
            
            subtotal = Decimal('0')
            for item in order.items.all():
                subtotal += Decimal(str(item.price)) * item.quantity
            
            # Calculate total with discounts
            total_discount = Decimal(str(order.manual_discount or 0)) + Decimal(str(order.coupon_discount or 0))
            order.total_amount = max(Decimal('0'), subtotal - total_discount + Decimal(str(order.delivery_charge)))
            order.save(update_fields=['total_amount', 'delivery_charge'])
    
    @admin.action(description="Mark selected orders as viewed")
    def mark_as_viewed(self, request, queryset):
        queryset.update(is_viewed=True)
    
    @admin.action(description="Mark selected orders as unviewed")
    def mark_as_unviewed(self, request, queryset):
        queryset.update(is_viewed=False)

@admin.register(SearchQuery)
class SearchQueryAdmin(ModelAdmin):
    list_display = ['query', 'count', 'last_searched']
    list_filter = [('last_searched', RangeDateTimeFilter)]
    search_fields = ['query']
    ordering = ['-count', '-last_searched']


@admin.register(StoreSettings)
class StoreSettingsAdmin(ModelAdmin):
    fieldsets = (
        (_(' Store Info'), {
            'fields': (
                'store_name',
                ('logo', 'logo_dark'),
                'favicon',
                'store_description',
            ),
            'classes': ['tab'],
        }),
        (_('Contact'), {
            'fields': (
                ('contact_email', 'contact_phone'),
                'address',
            ),
            'classes': ['tab'],
        }),
        (_(' Social'), {
            'fields': (
                ('facebook_url', 'instagram_url'),
                ('twitter_url', 'linkedin_url'),
            ),
            'classes': ['tab'],
        }),
        (_(' Delivery'), {
            'fields': (
                ('delivery_charge_inside_dhaka', 'delivery_charge_outside_dhaka'),
                ('currency', 'currency_symbol'),
            ),
            'classes': ['tab'],
        }),
        (_(' SEO'), {
            'fields': (
                'meta_title',
                'meta_description',
                'meta_keywords',
            ),
            'classes': ['tab'],
        }),
        (_('Policies'), {
            'fields': (
                'shipping_policy',
                'return_policy',
                'privacy_policy',
                'terms_conditions',
            ),
            'classes': ['tab'],
        }),
        (_('Facebook Pixel'), {
            'fields': (
                ('facebook_pixel_id', 'facebook_pixel_enabled'),
                'facebook_pixel_debug',
            ),
            'classes': ['tab'],
        }),
        (_('Custom Code'), {
            'fields': (
                'header_code',
                'footer_code',
            ),
            'classes': ['tab'],
        }),
        (_(' Settings'), {
            'fields': (
                'maintenance_mode',
            ),
            'classes': ['tab'],
        }),
    )


@admin.register(SpecialOffer)
class SpecialOfferAdmin(ModelAdmin):
    list_display = ['title', 'discount_percentage', 'serial', 'is_active']
    list_editable = ['serial', 'is_active']
    ordering = ['serial']


@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ['name', 'subject', 'email', 'is_read', 'replied', 'created_at']
    list_filter = ['is_read', 'replied', ('created_at', RangeDateTimeFilter)]
    search_fields = ['name', 'email', 'subject', 'message']
    list_editable = ['is_read', 'replied']
    readonly_fields = ['name', 'email', 'phone', 'subject', 'message', 'created_at']
