from django.db import models

class Color(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название цвета')
    hex_code = models.CharField(max_length=7, verbose_name='HEX код', blank=True, 
                                help_text='Например: #FF0000')
    description = models.TextField(verbose_name='Описание цвета', blank=True)
    base_price_addition = models.DecimalField(max_digits=10, decimal_places=2, default=0, 
                                             verbose_name='Базовая прибавка к цене')
    base_stock_quantity = models.PositiveIntegerField(default=0, 
                                                      verbose_name='Базовое количество на складе')
    base_delivery_time = models.PositiveIntegerField(default=0, 
                                                     verbose_name='Базовое время поставки (дни)')
    
    class Meta:
        verbose_name = 'Цвет'
        verbose_name_plural = 'Цвета'
    
    def __str__(self):
        return self.name

class Material(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название материала')
    description = models.TextField(verbose_name='Описание материала', blank=True)
    base_price_addition = models.DecimalField(max_digits=10, decimal_places=2, default=0, 
                                             verbose_name='Базовая прибавка к цене')
    base_stock_quantity = models.PositiveIntegerField(default=0, 
                                                      verbose_name='Базовое количество на складе')
    base_delivery_time = models.PositiveIntegerField(default=0, 
                                                     verbose_name='Базовое время поставки (дни)')
    
    class Meta:
        verbose_name = 'Материал'
        verbose_name_plural = 'Материалы'
    
    def __str__(self):
        return self.name

class ProductColorValue(models.Model):
    product = models.ForeignKey('Product', on_delete=models.CASCADE, verbose_name='Товар')
    color = models.ForeignKey(Color, on_delete=models.CASCADE, verbose_name='Цвет')
    custom_price_addition = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, 
                                               verbose_name='Кастомная прибавка к цене')
    custom_stock_quantity = models.PositiveIntegerField(null=True, blank=True, 
                                                       verbose_name='Кастомное количество на складе')
    custom_delivery_time = models.PositiveIntegerField(null=True, blank=True, 
                                                      verbose_name='Кастомное время поставки (дни)')
    
    class Meta:
        verbose_name = 'Цвет товара'
        verbose_name_plural = 'Цвета товаров'
        unique_together = ['product', 'color']
    
    def __str__(self):
        return f"{self.color.name} - {self.product.name}"

class ProductMaterialValue(models.Model):
    product = models.ForeignKey('Product', on_delete=models.CASCADE, verbose_name='Товар')
    material = models.ForeignKey(Material, on_delete=models.CASCADE, verbose_name='Материал')
    custom_price_addition = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, 
                                               verbose_name='Кастомная прибавка к цене')
    custom_stock_quantity = models.PositiveIntegerField(null=True, blank=True, 
                                                       verbose_name='Кастомное количество на складе')
    custom_delivery_time = models.PositiveIntegerField(null=True, blank=True, 
                                                      verbose_name='Кастомное время поставки (дни)')
    
    class Meta:
        verbose_name = 'Материал товара'
        verbose_name_plural = 'Материалы товаров'
        unique_together = ['product', 'material']
    
    def __str__(self):
        return f"{self.material.name} - {self.product.name}"

class Category(models.Model):
    categoryID = models.PositiveIntegerField(primary_key=True, verbose_name='ID категории')
    categoryName = models.CharField(max_length=100, verbose_name='Название Категории')
    
    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return f"{self.categoryName}"

class Product(models.Model):
    productID = models.PositiveIntegerField(primary_key=True, verbose_name='Уникальный идентификатор товара')
    name = models.CharField(max_length=255, verbose_name='Название товара')
    description = models.TextField(verbose_name='Описание товара')
    manufacturer = models.CharField(max_length=45, verbose_name='Производитель товара')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    discount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Скидка')
    weight = models.CharField(max_length=45, verbose_name='Вес товара')
    width = models.CharField(max_length=45, verbose_name='Ширина товара')
    height = models.CharField(max_length=45, verbose_name='Высота товара')

    categories = models.ManyToManyField(Category, related_name='products', verbose_name='Категории', blank=True)
    
    colors = models.ManyToManyField(
        Color, 
        through=ProductColorValue,
        through_fields=('product', 'color'),
        related_name='products',
        verbose_name='Цвета',
        blank=True
    )
    
    materials = models.ManyToManyField(
        Material, 
        through=ProductMaterialValue,
        through_fields=('product', 'material'),
        related_name='products',
        verbose_name='Материалы',
        blank=True
    )
    
    class Meta:
        verbose_name = 'Продукт'
        verbose_name_plural = 'Продукты'

    def __str__(self):
        return f"{self.name}"

class Image(models.Model):
    product = models.ForeignKey(Product, related_name='images', verbose_name='Продукт', on_delete=models.CASCADE, null=True, blank=True)
    image = models.ImageField(upload_to='images/')

    class Meta:
        verbose_name = 'Изображение'
        verbose_name_plural = 'Изображения'

    def __str__(self):
        return f"Фото"
    
class Order(models.Model):
    STATUS_CHOICES = [
        ('active', 'Активная'),
        ('completed', 'Завершённая'),
        ('cancelled', 'Отменённая'),
    ]
    
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    email = models.EmailField(verbose_name='Email', blank=True, null=True)
    comment = models.TextField(verbose_name='Комментарий', blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name='Статус')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    
    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Заказ #{self.id} - {self.last_name} {self.first_name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='Заказ')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    color = models.ForeignKey(Color, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Цвет')
    material = models.ForeignKey(Material, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Материал')
    quantity = models.PositiveIntegerField(default=1, verbose_name='Количество')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена на момент заказа')
    
    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"