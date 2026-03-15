from rest_framework import serializers
from .models import Product, Category, Image, Order, OrderItem, Color, Material, ProductColorValue, ProductMaterialValue

class ProductColorValueSerializer(serializers.ModelSerializer):
    color_id = serializers.IntegerField(source='color.id')
    color_name = serializers.CharField(source='color.name', read_only=True)
    color_hex = serializers.CharField(source='color.hex_code', read_only=True)
    color_description = serializers.CharField(source='color.description', read_only=True)
    
    price_addition = serializers.SerializerMethodField()
    stock_quantity = serializers.SerializerMethodField()
    delivery_time = serializers.SerializerMethodField()

    class Meta:
        model = ProductColorValue
        fields = [
            'id', 'color_id', 'color_name', 'color_hex', 'color_description',
            'price_addition', 'stock_quantity', 'delivery_time'
        ]

    def get_price_addition(self, obj):
        return obj.custom_price_addition if obj.custom_price_addition is not None else obj.color.base_price_addition

    def get_stock_quantity(self, obj):
        return obj.custom_stock_quantity if obj.custom_stock_quantity is not None else obj.color.base_stock_quantity

    def get_delivery_time(self, obj):
        return obj.custom_delivery_time if obj.custom_delivery_time is not None else obj.color.base_delivery_time

class ProductMaterialValueSerializer(serializers.ModelSerializer):
    material_id = serializers.IntegerField(source='material.id')
    material_name = serializers.CharField(source='material.name', read_only=True)
    material_description = serializers.CharField(source='material.description', read_only=True)
    
    price_addition = serializers.SerializerMethodField()
    stock_quantity = serializers.SerializerMethodField()
    delivery_time = serializers.SerializerMethodField()

    class Meta:
        model = ProductMaterialValue
        fields = [
            'id', 'material_id', 'material_name', 'material_description',
            'price_addition', 'stock_quantity', 'delivery_time'
        ]

    def get_price_addition(self, obj):
        return obj.custom_price_addition if obj.custom_price_addition is not None else obj.material.base_price_addition

    def get_stock_quantity(self, obj):
        return obj.custom_stock_quantity if obj.custom_stock_quantity is not None else obj.material.base_stock_quantity

    def get_delivery_time(self, obj):
        return obj.custom_delivery_time if obj.custom_delivery_time is not None else obj.material.base_delivery_time

class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = ['id', 'name', 'hex_code', 'description', 'base_price_addition', 
                 'base_stock_quantity', 'base_delivery_time']

class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ['id', 'name', 'description', 'base_price_addition', 
                 'base_stock_quantity', 'base_delivery_time']

class ImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Image
        fields = ['id', 'image']

class ProductShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['productID', 'name', 'price']

class ProductSerializer(serializers.ModelSerializer):
    images = ImageSerializer(many=True, read_only=True)
    colors = ProductColorValueSerializer(source='productcolorvalue_set', many=True, read_only=True)
    materials = ProductMaterialValueSerializer(source='productmaterialvalue_set', many=True, read_only=True)
    categories = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = ['productID', 'name', 'description', 'manufacturer', 'price', 'discount', 
                 'images', 'colors', 'materials', 'categories', 'weight', 'width', 'height']

    def get_categories(self, obj):
        return [category.categoryID for category in obj.categories.all()]

class CategorySerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['categoryID', 'categoryName', 'products']

# Сериализатор для чтения OrderItem (GET запросы)
class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_id = serializers.IntegerField(source='product.productID', read_only=True)
    color_name = serializers.CharField(source='color.name', read_only=True, allow_null=True)
    color_id = serializers.IntegerField(source='color.id', read_only=True, allow_null=True)
    material_name = serializers.CharField(source='material.name', read_only=True, allow_null=True)
    material_id = serializers.IntegerField(source='material.id', read_only=True, allow_null=True)
    
    class Meta:
        model = OrderItem
        fields = [
            'id', 'product_id', 'product_name', 
            'color_id', 'color_name', 
            'material_id', 'material_name', 
            'quantity', 'price'
        ]
class OrderItemCreateSerializer(serializers.Serializer):
    product = serializers.IntegerField(required=True)
    color = serializers.IntegerField(required=False, allow_null=True)
    material = serializers.IntegerField(required=False, allow_null=True)
    quantity = serializers.IntegerField(required=True, min_value=1)
    price = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
    
    def validate_product(self, value):
        try:
            Product.objects.get(productID=value)
        except Product.DoesNotExist:
            raise serializers.ValidationError(f"Товар с ID {value} не найден")
        return value
    
    def validate_color(self, value):
        if value:
            try:
                Color.objects.get(id=value)
            except Color.DoesNotExist:
                raise serializers.ValidationError(f"Цвет с ID {value} не найден")
        return value
    
    def validate_material(self, value):
        if value:
            try:
                Material.objects.get(id=value)
            except Material.DoesNotExist:
                raise serializers.ValidationError(f"Материал с ID {value} не найден")
        return value

# Сериализатор для чтения OrderItem (GET запросы)
class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_id = serializers.IntegerField(source='product.productID', read_only=True)
    color_name = serializers.CharField(source='color.name', read_only=True, allow_null=True)
    color_id = serializers.IntegerField(source='color.id', read_only=True, allow_null=True)
    material_name = serializers.CharField(source='material.name', read_only=True, allow_null=True)
    material_id = serializers.IntegerField(source='material.id', read_only=True, allow_null=True)
    
    class Meta:
        model = OrderItem
        fields = [
            'id', 'product_id', 'product_name', 
            'color_id', 'color_name', 
            'material_id', 'material_name', 
            'quantity', 'price'
        ]

# Сериализатор для создания заказа (POST запросы)
class OrderCreateSerializer(serializers.ModelSerializer):
    items = OrderItemCreateSerializer(many=True, required=True)
    
    class Meta:
        model = Order
        fields = ['first_name', 'last_name', 'phone', 'email', 'comment', 'status', 'items']
        extra_kwargs = {
            'status': {'read_only': True},  # Статус только для чтения при создании
            'email': {'required': False, 'allow_blank': True},
            'comment': {'required': False, 'allow_blank': True}
        }
    
    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError("Список товаров не может быть пустым")
        return value
    
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        
        # Создаем заказ
        order = Order.objects.create(**validated_data)
        
        # Создаем элементы заказа
        for item_data in items_data:
            # Получаем объекты по ID
            product = Product.objects.get(productID=item_data['product'])
            color = Color.objects.get(id=item_data['color']) if item_data.get('color') else None
            material = Material.objects.get(id=item_data['material']) if item_data.get('material') else None
            
            OrderItem.objects.create(
                order=order,
                product=product,
                color=color,
                material=material,
                quantity=item_data['quantity'],
                price=item_data['price']
            )
        
        return order

# Сериализатор для чтения заказов (GET запросы)
class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    full_name = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Order
        fields = ['id', 'first_name', 'last_name', 'full_name', 'phone', 'email', 
                 'comment', 'status', 'status_display', 'created_at', 'updated_at', 'items']
    
    def get_full_name(self, obj):
        return f"{obj.last_name} {obj.first_name}"