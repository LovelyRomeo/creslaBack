from rest_framework import viewsets, status
from rest_framework.response import Response
from .models import Product, Category, Image, Color, Material, Order, OrderItem, ProductColorValue, ProductMaterialValue
from .serializers import ProductSerializer, OrderSerializer, CategorySerializer, ImageSerializer, ColorSerializer, MaterialSerializer, OrderCreateSerializer
from django.db import transaction
from django.utils import timezone

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class ImagesViewSet(viewsets.ModelViewSet):
    queryset = Image.objects.all()
    serializer_class = ImageSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class ColorViewSet(viewsets.ModelViewSet):
    queryset = Color.objects.all()
    serializer_class = ColorSerializer

class MaterialViewSet(viewsets.ModelViewSet):
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer
    
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        items_data = request.data.get('items', [])
        for item_data in items_data:
            product_id = item_data.get('product')
            color_id = item_data.get('color')
            material_id = item_data.get('material')
            quantity = item_data.get('quantity', 1)
            
            try:
                product = Product.objects.get(productID=product_id)
                
                if color_id:
                    try:
                        color_value = ProductColorValue.objects.get(
                            product=product, 
                            color_id=color_id
                        )
                        stock = color_value.custom_stock_quantity if color_value.custom_stock_quantity is not None else color_value.color.base_stock_quantity
                        if stock < quantity:
                            return Response(
                                {'error': f'Недостаточно товара цвета {color_value.color.name}. Доступно: {stock}'},
                                status=status.HTTP_400_BAD_REQUEST
                            )
                    except ProductColorValue.DoesNotExist:
                        return Response(
                            {'error': f'Цвет с ID {color_id} не доступен для товара {product.name}'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                
                if material_id:
                    try:
                        material_value = ProductMaterialValue.objects.get(
                            product=product, 
                            material_id=material_id
                        )
                        stock = material_value.custom_stock_quantity if material_value.custom_stock_quantity is not None else material_value.material.base_stock_quantity
                        if stock < quantity:
                            return Response(
                                {'error': f'Недостаточно товара из материала {material_value.material.name}. Доступно: {stock}'},
                                status=status.HTTP_400_BAD_REQUEST
                            )
                    except ProductMaterialValue.DoesNotExist:
                        return Response(
                            {'error': f'Материал с ID {material_id} не доступен для товара {product.name}'},
                            status=status.HTTP_400_BAD_REQUEST
                        )
                        
            except Product.DoesNotExist:
                return Response(
                    {'error': f'Товар с ID {product_id} не найден'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        order = serializer.save()
        
        for item_data in items_data:
            product_id = item_data.get('product')
            color_id = item_data.get('color')
            material_id = item_data.get('material')
            quantity = item_data.get('quantity', 1)
            
            product = Product.objects.get(productID=product_id)
            
            if color_id:
                try:
                    color_value = ProductColorValue.objects.get(
                        product=product, 
                        color_id=color_id
                    )
                    if color_value.custom_stock_quantity is not None:
                        color_value.custom_stock_quantity -= quantity
                        color_value.save()
                    else:
                        color = color_value.color
                        color.base_stock_quantity -= quantity
                        color.save()
                except ProductColorValue.DoesNotExist:
                    print(f"⚠️ Предупреждение: ProductColorValue не найдено для product_id={product_id}, color_id={color_id}")
            
            if material_id:
                try:
                    material_value = ProductMaterialValue.objects.get(
                        product=product, 
                        material_id=material_id
                    )
                    if material_value.custom_stock_quantity is not None:
                        material_value.custom_stock_quantity -= quantity
                        material_value.save()
                    else:
                        material = material_value.material
                        material.base_stock_quantity -= quantity
                        material.save()
                except ProductMaterialValue.DoesNotExist:
                    print(f"⚠️ Предупреждение: ProductMaterialValue не найдено для product_id={product_id}, material_id={material_id}")
        
        response_serializer = OrderSerializer(order, context={'request': request})
        
        print("\n" + "="*50)
        print("🔔 НОВЫЙ ЗАКАЗ ПОЛУЧЕН!")
        print("="*50)
        print(f"ID заказа: {order.id}")
        print(f"Клиент: {order.last_name} {order.first_name}")
        print(f"Телефон: {order.phone}")
        print("="*50 + "\n")
        
        headers = self.get_success_headers(response_serializer.data)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    @transaction.atomic
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        old_status = instance.status
        
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        
        self.perform_update(serializer)

        if old_status != 'cancelled' and instance.status == 'cancelled':
            self.return_items_to_stock(instance)
        
        elif old_status == 'cancelled' and instance.status != 'cancelled':
            self.decrease_stock_for_order(instance)
        
        return Response(serializer.data)
    
    def return_items_to_stock(self, order):
        for item in order.items.all():
            product = item.product
            color_id = item.color.id if item.color else None
            material_id = item.material.id if item.material else None
            quantity = item.quantity
            
            if color_id:
                color_value = ProductColorValue.objects.get(
                    product=product, 
                    color_id=color_id
                )
                if color_value.custom_stock_quantity is not None:
                    color_value.custom_stock_quantity += quantity
                    color_value.save()
                else:
                    color = color_value.color
                    color.base_stock_quantity += quantity
                    color.save()
            
            if material_id:
                material_value = ProductMaterialValue.objects.get(
                    product=product, 
                    material_id=material_id
                )
                if material_value.custom_stock_quantity is not None:
                    material_value.custom_stock_quantity += quantity
                    material_value.save()
                else:
                    material = material_value.material
                    material.base_stock_quantity += quantity
                    material.save()
        
        print(f"✅ Товары возвращены на склад для отмененного заказа #{order.id}")
    
    def decrease_stock_for_order(self, order):
        for item in order.items.all():
            product = item.product
            color_id = item.color.id if item.color else None
            material_id = item.material.id if item.material else None
            quantity = item.quantity
            
            if color_id:
                color_value = ProductColorValue.objects.get(
                    product=product, 
                    color_id=color_id
                )
                if color_value.custom_stock_quantity is not None:
                    color_value.custom_stock_quantity -= quantity
                    color_value.save()
                else:
                    color = color_value.color
                    color.base_stock_quantity -= quantity
                    color.save()
            
            if material_id:
                material_value = ProductMaterialValue.objects.get(
                    product=product, 
                    material_id=material_id
                )
                if material_value.custom_stock_quantity is not None:
                    material_value.custom_stock_quantity -= quantity
                    material_value.save()
                else:
                    material = material_value.material
                    material.base_stock_quantity -= quantity
                    material.save()
        
        print(f"📦 Количество товаров уменьшено для заказа #{order.id}")