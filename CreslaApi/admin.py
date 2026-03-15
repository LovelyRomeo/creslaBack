from django.contrib import admin
from .models import Category, Order, OrderItem, Product, Image, Color, Material, ProductColorValue, ProductMaterialValue
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.utils.html import format_html

class ProductColorValueInline(admin.TabularInline):
    model = ProductColorValue
    extra = 1
    verbose_name = "Цвет товара"
    verbose_name_plural = "Цвета товара"

class ProductMaterialValueInline(admin.TabularInline):
    model = ProductMaterialValue
    extra = 1
    verbose_name = "Материал товара"
    verbose_name_plural = "Материалы товара"

class ProductImageInline(admin.TabularInline):
    model = Image
    extra = 1
    verbose_name = "Изображение"
    verbose_name_plural = "Изображения"
    fields = ['image', 'get_image_preview']
    readonly_fields = ['get_image_preview']
    
    def get_image_preview(self, obj):
        if obj.image:
            return f'<img src="{obj.image.url}" style="max-height: 100px; max-width: 100px;" />'
        return "Нет изображения"
    get_image_preview.allow_tags = True
    get_image_preview.short_description = "Превью"

class ProductInline(admin.TabularInline):
    model = Product.categories.through
    extra = 1
    verbose_name = "Товар в категории"
    verbose_name_plural = "Товары в категории"

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    verbose_name = "Товар в заказе"
    verbose_name_plural = "Товары в заказе"
    readonly_fields = ['product', 'color', 'material', 'quantity', 'price', 'get_product_info', 'get_stock_info']
    fields = ['get_product_info', 'color', 'material', 'quantity', 'price', 'get_stock_info']
    can_delete = False
    
    def get_product_info(self, obj):
        if obj.product:
            return f"{obj.product.name} (ID: {obj.product.productID})"
        return "-"
    get_product_info.short_description = "Товар"
    
    def get_stock_info(self, obj):
        """Показывает информацию о наличии на складе"""
        if not obj.product:
            return "-"
        
        stock_info = []
        
        # Информация о цвете
        if obj.color:
            try:
                color_value = ProductColorValue.objects.get(
                    product=obj.product, 
                    color=obj.color
                )
                stock = color_value.custom_stock_quantity if color_value.custom_stock_quantity is not None else obj.color.base_stock_quantity
                stock_info.append(f"Цвет {obj.color.name}: {stock} шт.")
            except ProductColorValue.DoesNotExist:
                stock_info.append(f"Цвет {obj.color.name}: Ошибка")
        
        # Информация о материале
        if obj.material:
            try:
                material_value = ProductMaterialValue.objects.get(
                    product=obj.product, 
                    material=obj.material
                )
                stock = material_value.custom_stock_quantity if material_value.custom_stock_quantity is not None else obj.material.base_stock_quantity
                stock_info.append(f"Материал {obj.material.name}: {stock} шт.")
            except ProductMaterialValue.DoesNotExist:
                stock_info.append(f"Материал {obj.material.name}: Ошибка")
        
        # Используем format_html для правильного отображения HTML
        if stock_info:
            return format_html("<br>".join(stock_info))
        return "-"
    get_stock_info.short_description = "Наличие на складе"
    
    def has_add_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False

# Регистрируем модели по одной
@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ['name', 'hex_code', 'base_price_addition', 'base_stock_quantity', 
                   'base_delivery_time', 'get_products_count']
    list_filter = ['base_delivery_time']
    search_fields = ['name']
    list_editable = ['base_price_addition', 'base_stock_quantity', 'base_delivery_time']
    
    def get_products_count(self, obj):
        return obj.products.count()
    get_products_count.short_description = 'Количество товаров'

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ['name', 'base_price_addition', 'base_stock_quantity', 
                   'base_delivery_time', 'get_products_count']
    list_filter = ['base_delivery_time']
    search_fields = ['name']
    list_editable = ['base_price_addition', 'base_stock_quantity', 'base_delivery_time']
    
    def get_products_count(self, obj):
        return obj.products.count()
    get_products_count.short_description = 'Количество товаров'

@admin.register(ProductColorValue)
class ProductColorValueAdmin(admin.ModelAdmin):
    list_display = ['color', 'product', 'get_price_addition', 'get_stock_quantity', 'get_delivery_time']
    list_filter = ['color', 'product']
    search_fields = ['color__name', 'product__name']
    
    def get_price_addition(self, obj):
        return obj.custom_price_addition if obj.custom_price_addition is not None else obj.color.base_price_addition
    get_price_addition.short_description = 'Прибавка к цене'
    
    def get_stock_quantity(self, obj):
        return obj.custom_stock_quantity if obj.custom_stock_quantity is not None else obj.color.base_stock_quantity
    get_stock_quantity.short_description = 'Количество на складе'
    
    def get_delivery_time(self, obj):
        return obj.custom_delivery_time if obj.custom_delivery_time is not None else obj.color.base_delivery_time
    get_delivery_time.short_description = 'Время поставки'

@admin.register(ProductMaterialValue)
class ProductMaterialValueAdmin(admin.ModelAdmin):
    list_display = ['material', 'product', 'get_price_addition', 'get_stock_quantity', 'get_delivery_time']
    list_filter = ['material', 'product']
    search_fields = ['material__name', 'product__name']
    
    def get_price_addition(self, obj):
        return obj.custom_price_addition if obj.custom_price_addition is not None else obj.material.base_price_addition
    get_price_addition.short_description = 'Прибавка к цене'
    
    def get_stock_quantity(self, obj):
        return obj.custom_stock_quantity if obj.custom_stock_quantity is not None else obj.material.base_stock_quantity
    get_stock_quantity.short_description = 'Количество на складе'
    
    def get_delivery_time(self, obj):
        return obj.custom_delivery_time if obj.custom_delivery_time is not None else obj.material.base_delivery_time
    get_delivery_time.short_description = 'Время поставки'

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['categoryID', 'categoryName', 'get_products_count']
    search_fields = ['categoryName', 'categoryID']
    list_filter = ['categoryName']
    ordering = ['categoryName']
    inlines = [ProductInline]
    exclude = ['products']
    
    def get_products_count(self, obj):
        return obj.products.count()
    get_products_count.short_description = 'Количество товаров'

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['productID', 'name', 'price', 'weight', 'width', 'height', 'manufacturer', 'get_categories_count', 
                   'get_colors_count', 'get_materials_count', 'get_first_image']
    search_fields = ['name', 'productID']
    list_filter = ['manufacturer', 'categories']
    ordering = ['productID']
    
    inlines = [ProductColorValueInline, ProductMaterialValueInline, ProductImageInline]
    
    def get_categories_count(self, obj):
        return obj.categories.count()
    get_categories_count.short_description = 'Количество категорий'
    
    def get_colors_count(self, obj):
        return obj.colors.count()
    get_colors_count.short_description = 'Количество цветов'
    
    def get_materials_count(self, obj):
        return obj.materials.count()
    get_materials_count.short_description = 'Количество материалов'
    
    def get_first_image(self, obj):
        first_image = obj.images.first()
        if first_image and first_image.image:
            return f'<img src="{first_image.image.url}" style="max-height: 50px; max-width: 50px;" />'
        return "Нет фото"
    get_first_image.allow_tags = True
    get_first_image.short_description = 'Фото'

@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ['id', 'product', 'image_preview']
    list_filter = ['product']
    search_fields = ['product__name']
    
    def image_preview(self, obj):
        if obj.image:
            return f'<img src="{obj.image.url}" style="max-height: 100px; max-width: 100px;" />'
        return "Нет изображения"
    image_preview.allow_tags = True
    image_preview.short_description = "Превью"

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'full_name', 'phone', 'email', 'status', 'created_at', 'order_total', 'items_count', 'stock_status']
    list_filter = ['status', 'created_at', 'items__product']
    search_fields = ['first_name', 'last_name', 'phone', 'email', 'comment', 'items__product__name']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at', 'display_order_total', 'display_items_list', 'display_stock_info']
    inlines = [OrderItemInline]
    actions = ['mark_as_completed', 'mark_as_cancelled', 'mark_as_active', 'export_orders_csv', 'restore_stock']
    
    fieldsets = (
        ('Контактная информация', {
            'fields': ('first_name', 'last_name', 'phone', 'email')
        }),
        ('Детали заказа', {
            'fields': ('comment', 'status', 'display_order_total')
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
        }),
    )
    
    def full_name(self, obj):
        return f"{obj.last_name} {obj.first_name}"
    full_name.short_description = 'ФИО'
    full_name.admin_order_field = ['last_name', 'first_name']
    
    def order_total(self, obj):
        total = sum(item.price * item.quantity for item in obj.items.all())
        return f"{total:,.2f} ₽".replace(',', ' ')
    order_total.short_description = 'Сумма'
    
    def display_order_total(self, obj):
        total = sum(item.price * item.quantity for item in obj.items.all())
        # Форматируем число: заменяем запятые на пробелы ДО передачи в format_html
        total_str = f"{total:,.2f}".replace(',', ' ')
        return format_html("<b>{} ₽</b>", total_str)
    display_order_total.short_description = 'Общая сумма'
    
    def items_count(self, obj):
        return obj.items.count()
    items_count.short_description = 'Кол-во товаров'
    
    def display_items_list(self, obj):
        items = obj.items.all()
        if not items:
            return "Нет товаров"
        
        html = '<table style="width: 100%; border-collapse: collapse;">'
        html += '<tr style="background: #f8f9fa; font-weight: bold;">'
        html += '<th style="padding: 8px; border: 1px solid #dee2e6;">Товар</th>'
        html += '<th style="padding: 8px; border: 1px solid #dee2e6;">Цвет</th>'
        html += '<th style="padding: 8px; border: 1px solid #dee2e6;">Материал</th>'
        html += '<th style="padding: 8px; border: 1px solid #dee2e6;">Кол-во</th>'
        html += '<th style="padding: 8px; border: 1px solid #dee2e6;">Цена</th>'
        html += '<th style="padding: 8px; border: 1px solid #dee2e6;">Сумма</th>'
        html += '</tr>'
        
        for item in items:
            color_name = item.color.name if item.color else "—"
            material_name = item.material.name if item.material else "—"
            total = item.price * item.quantity
            
            html += '<tr>'
            html += f'<td style="padding: 8px; border: 1px solid #dee2e6;">{item.product.name}</td>'
            html += f'<td style="padding: 8px; border: 1px solid #dee2e6;">{color_name}</td>'
            html += f'<td style="padding: 8px; border: 1px solid #dee2e6;">{material_name}</td>'
            html += f'<td style="padding: 8px; border: 1px solid #dee2e6;">{item.quantity}</td>'
            html += f'<td style="padding: 8px; border: 1px solid #dee2e6;">{item.price} ₽</td>'
            html += f'<td style="padding: 8px; border: 1px solid #dee2e6;">{total} ₽</td>'
            html += '</tr>'
        
        html += '</table>'
        return format_html(html)
    display_items_list.short_description = 'Товары в заказе'
    
    def display_stock_info(self, obj):
        """Информация о наличии товаров на складе"""
        items = obj.items.all()
        if not items:
            return "Нет товаров"
        
        html = '<table style="width: 100%; border-collapse: collapse;">'
        html += '<tr style="background: #f8f9fa; font-weight: bold;">'
        html += '<th style="padding: 8px; border: 1px solid #dee2e6;">Товар</th>'
        html += '<th style="padding: 8px; border: 1px solid #dee2e6;">Цвет</th>'
        html += '<th style="padding: 8px; border: 1px solid #dee2e6;">Материал</th>'
        html += '<th style="padding: 8px; border: 1px solid #dee2e6;">Остаток</th>'
        html += '</tr>'
        
        for item in items:
            color_name = item.color.name if item.color else "—"
            material_name = item.material.name if item.material else "—"
            
            # Получаем остатки
            color_stock = "—"
            material_stock = "—"
            
            if item.color:
                try:
                    color_value = ProductColorValue.objects.get(
                        product=item.product, 
                        color=item.color
                    )
                    color_stock = color_value.custom_stock_quantity if color_value.custom_stock_quantity is not None else item.color.base_stock_quantity
                except ProductColorValue.DoesNotExist:
                    color_stock = "Ошибка"
            
            if item.material:
                try:
                    material_value = ProductMaterialValue.objects.get(
                        product=item.product, 
                        material=item.material
                    )
                    material_stock = material_value.custom_stock_quantity if material_value.custom_stock_quantity is not None else item.material.base_stock_quantity
                except ProductMaterialValue.DoesNotExist:
                    material_stock = "Ошибка"
            
            stock_display = f"Цвет: {color_stock} шт.<br>Материал: {material_stock} шт."
            
            html += '<tr>'
            html += f'<td style="padding: 8px; border: 1px solid #dee2e6;">{item.product.name}</td>'
            html += f'<td style="padding: 8px; border: 1px solid #dee2e6;">{color_name}</td>'
            html += f'<td style="padding: 8px; border: 1px solid #dee2e6;">{material_name}</td>'
            html += f'<td style="padding: 8px; border: 1px solid #dee2e6;">{stock_display}</td>'
            html += '</tr>'
        
        html += '</table>'
        return format_html(html)
    display_stock_info.short_description = 'Наличие на складе'
    
    def stock_status(self, obj):
        """Статус наличия для списка заказов"""
        items = obj.items.all()
        if not items:
            return "—"
        
        low_stock = False
        for item in items:
            if item.color:
                try:
                    color_value = ProductColorValue.objects.get(
                        product=item.product, 
                        color=item.color
                    )
                    stock = color_value.custom_stock_quantity if color_value.custom_stock_quantity is not None else item.color.base_stock_quantity
                    if stock < item.quantity:
                        low_stock = True
                        break
                except ProductColorValue.DoesNotExist:
                    low_stock = True
                    break
            
            if item.material:
                try:
                    material_value = ProductMaterialValue.objects.get(
                        product=item.product, 
                        material=item.material
                    )
                    stock = material_value.custom_stock_quantity if material_value.custom_stock_quantity is not None else item.material.base_stock_quantity
                    if stock < item.quantity:
                        low_stock = True
                        break
                except ProductMaterialValue.DoesNotExist:
                    low_stock = True
                    break
        
        if low_stock:
            return format_html('<span style="color: #dc3545; font-weight: bold;">⚠️ Мало</span>')
        return format_html('<span style="color: #28a745;">✅ Есть</span>')
    stock_status.short_description = 'Наличие'
    
    def save_model(self, request, obj, form, change):
        """Сохранение модели с проверкой статуса"""
        if change:
            old_obj = Order.objects.get(pk=obj.pk)
            old_status = old_obj.status
            
            # Если статус меняется на "отменён"
            if old_status != 'cancelled' and obj.status == 'cancelled':
                with transaction.atomic():
                    super().save_model(request, obj, form, change)
                    self.return_items_to_stock(obj)
                    messages.success(request, f'✅ Заказ #{obj.id} отменён. Товары возвращены на склад.')
            
            # Если статус меняется с "отменён" на другой
            elif old_status == 'cancelled' and obj.status != 'cancelled':
                with transaction.atomic():
                    # Проверяем наличие перед восстановлением
                    if self.check_stock_before_reactivate(obj):
                        super().save_model(request, obj, form, change)
                        self.decrease_stock_for_order(obj)
                        messages.success(request, f'📦 Заказ #{obj.id} восстановлен. Товары списаны со склада.')
                    else:
                        obj.status = 'cancelled'
                        super().save_model(request, obj, form, change)
                        messages.error(request, f'❌ Недостаточно товаров на складе для восстановления заказа #{obj.id}')
            
            else:
                super().save_model(request, obj, form, change)
                if old_status != obj.status:
                    messages.info(request, f'📦 Статус заказа #{obj.id} изменён')
        else:
            super().save_model(request, obj, form, change)
            messages.success(request, f'✅ Новый заказ #{obj.id} создан!')
    
    def check_stock_before_reactivate(self, order):
        """Проверка наличия товаров перед восстановлением заказа"""
        for item in order.items.all():
            # Проверяем цвет
            if item.color:
                try:
                    color_value = ProductColorValue.objects.get(
                        product=item.product, 
                        color=item.color
                    )
                    stock = color_value.custom_stock_quantity if color_value.custom_stock_quantity is not None else item.color.base_stock_quantity
                    if stock < item.quantity:
                        return False
                except ProductColorValue.DoesNotExist:
                    return False
            
            # Проверяем материал
            if item.material:
                try:
                    material_value = ProductMaterialValue.objects.get(
                        product=item.product, 
                        material=item.material
                    )
                    stock = material_value.custom_stock_quantity if material_value.custom_stock_quantity is not None else item.material.base_stock_quantity
                    if stock < item.quantity:
                        return False
                except ProductMaterialValue.DoesNotExist:
                    return False
        
        return True
    
    def return_items_to_stock(self, order):
        """Возврат товаров на склад"""
        for item in order.items.all():
            # Возвращаем по цвету
            if item.color:
                try:
                    color_value = ProductColorValue.objects.get(
                        product=item.product, 
                        color=item.color
                    )
                    if color_value.custom_stock_quantity is not None:
                        color_value.custom_stock_quantity += item.quantity
                        color_value.save()
                    else:
                        color = item.color
                        color.base_stock_quantity += item.quantity
                        color.save()
                except ProductColorValue.DoesNotExist:
                    pass
            
            # Возвращаем по материалу
            if item.material:
                try:
                    material_value = ProductMaterialValue.objects.get(
                        product=item.product, 
                        material=item.material
                    )
                    if material_value.custom_stock_quantity is not None:
                        material_value.custom_stock_quantity += item.quantity
                        material_value.save()
                    else:
                        material = item.material
                        material.base_stock_quantity += item.quantity
                        material.save()
                except ProductMaterialValue.DoesNotExist:
                    pass
        
        print(f"✅ Товары возвращены на склад для отмененного заказа #{order.id}")
    
    def decrease_stock_for_order(self, order):
        """Уменьшение количества товаров на складе"""
        for item in order.items.all():
            # Уменьшаем по цвету
            if item.color:
                try:
                    color_value = ProductColorValue.objects.get(
                        product=item.product, 
                        color=item.color
                    )
                    if color_value.custom_stock_quantity is not None:
                        color_value.custom_stock_quantity -= item.quantity
                        color_value.save()
                    else:
                        color = item.color
                        color.base_stock_quantity -= item.quantity
                        color.save()
                except ProductColorValue.DoesNotExist:
                    pass
            
            # Уменьшаем по материалу
            if item.material:
                try:
                    material_value = ProductMaterialValue.objects.get(
                        product=item.product, 
                        material=item.material
                    )
                    if material_value.custom_stock_quantity is not None:
                        material_value.custom_stock_quantity -= item.quantity
                        material_value.save()
                    else:
                        material = item.material
                        material.base_stock_quantity -= item.quantity
                        material.save()
                except ProductMaterialValue.DoesNotExist:
                    pass
        
        print(f"📦 Количество товаров уменьшено для заказа #{order.id}")
    
    # Actions
    def mark_as_completed(self, request, queryset):
        with transaction.atomic():
            for order in queryset:
                if order.status != 'completed':
                    order.status = 'completed'
                    order.save()
        self.message_user(request, f'✅ {queryset.count()} заказов отмечены как завершенные')
    mark_as_completed.short_description = "Отметить как завершенные"
    
    def mark_as_cancelled(self, request, queryset):
        with transaction.atomic():
            for order in queryset:
                if order.status != 'cancelled':
                    old_status = order.status
                    order.status = 'cancelled'
                    order.save()
                    if old_status != 'cancelled':
                        self.return_items_to_stock(order)
        self.message_user(request, f'❌ {queryset.count()} заказов отменены. Товары возвращены на склад.')
    mark_as_cancelled.short_description = "Отменить заказы (с возвратом товаров)"
    
    def mark_as_active(self, request, queryset):
        with transaction.atomic():
            restored = 0
            failed = 0
            
            for order in queryset:
                if order.status == 'cancelled':
                    if self.check_stock_before_reactivate(order):
                        order.status = 'active'
                        order.save()
                        self.decrease_stock_for_order(order)
                        restored += 1
                    else:
                        failed += 1
            
            if restored > 0:
                self.message_user(request, f'📦 {restored} заказов восстановлены. Товары списаны со склада.')
            if failed > 0:
                self.message_user(request, f'❌ {failed} заказов не могут быть восстановлены (недостаточно товаров)', level='ERROR')
    mark_as_active.short_description = "Восстановить отмененные заказы"
    
    def restore_stock(self, request, queryset):
        """Принудительное восстановление товаров на складе"""
        with transaction.atomic():
            for order in queryset:
                self.return_items_to_stock(order)
        
        self.message_user(request, f'✅ Товары возвращены на склад для {queryset.count()} заказов')
    restore_stock.short_description = "Вернуть товары на склад (принудительно)"
    
    def export_orders_csv(self, request, queryset):
        import csv
        from django.http import HttpResponse
        from datetime import datetime
        
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="orders_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        response.write(u'\ufeff'.encode('utf8'))
        
        writer = csv.writer(response)
        writer.writerow(['ID', 'ФИО', 'Телефон', 'Email', 'Статус', 'Дата', 'Сумма', 'Товары'])
        
        for order in queryset:
            total = sum(item.price * item.quantity for item in order.items.all())
            items_list = ", ".join([f"{item.product.name} x{item.quantity}" for item in order.items.all()])
            
            writer.writerow([
                order.id,
                f"{order.last_name} {order.first_name}",
                order.phone,
                order.email or '',
                order.get_status_display(),
                order.created_at.strftime('%d.%m.%Y %H:%M'),
                f"{total:,.2f}".replace(',', ' '),
                items_list
            ])
        
        return response
    export_orders_csv.short_description = "📊 Экспортировать заказы в CSV"