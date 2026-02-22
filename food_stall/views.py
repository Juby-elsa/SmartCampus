from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum
from .models import FoodStall, MenuItem, Category, TimeSlot, Order, OrderItem
import datetime

@login_required
def stall_list(request):
    stalls = FoodStall.objects.filter(is_active=True)
    return render(request, 'food_stall/stall_list.html', {'stalls': stalls})

@login_required
def stall_detail(request, stall_id):
    stall = get_object_or_404(FoodStall, id=stall_id, is_active=True)
    categories = Category.objects.filter(items__stall=stall).distinct()
    menu_items = MenuItem.objects.filter(stall=stall, is_available=True)
    return render(request, 'food_stall/stall_detail.html', {
        'stall': stall,
        'categories': categories,
        'menu_items': menu_items
    })

@login_required
def add_to_cart(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id, is_available=True)
    cart = request.session.get('cart', {})
    
    item_id_str = str(item_id)
    if item_id_str in cart:
        cart[item_id_str]['quantity'] += 1
    else:
        cart[item_id_str] = {
            'name': item.name,
            'price': str(item.price),
            'quantity': 1,
            'stall_id': item.stall.id,
            'stall_name': item.stall.name
        }
    
    request.session['cart'] = cart
    request.session.modified = True
    messages.success(request, f"Added {item.name} to cart.")
    return redirect('stall_detail', stall_id=item.stall.id)

@login_required
def update_cart(request, item_id, action):
    cart = request.session.get('cart', {})
    item_id = str(item_id)
    
    if item_id in cart:
        if action == 'add':
            cart[item_id]['quantity'] += 1
        elif action == 'remove':
            cart[item_id]['quantity'] -= 1
            if cart[item_id]['quantity'] <= 0:
                del cart[item_id]
        
        request.session['cart'] = cart
        request.session.modified = True
    
    return redirect('view_cart')

@login_required
def remove_from_cart(request, item_id):
    cart = request.session.get('cart', {})
    item_id = str(item_id)
    
    if item_id in cart:
        del cart[item_id]
        request.session['cart'] = cart
        request.session.modified = True
        
    return redirect('view_cart')

@login_required
def view_cart(request):
    cart = request.session.get('cart', {})
    
    total = 0
    if cart:
        for item in cart.values():
            try:
                total += float(item.get('price', 0)) * item.get('quantity', 0)
            except (ValueError, TypeError):
                continue
    
    time_slots = TimeSlot.objects.all()
    slots_with_status = []
    today = datetime.date.today()
    
    best_slot = None
    min_utilization = 101 # Start above 100%
    
    for slot in time_slots:
        order_count = Order.objects.filter(time_slot=slot, order_date=today).count()
        util_pct = (order_count / slot.max_orders * 100) if slot.max_orders > 0 else 0
        
        status_color = 'green' # Low congestion
        if util_pct >= 90:
            status_color = 'red' # Full/Nearly Full
        elif util_pct >= 60:
            status_color = 'yellow' # High congestion
            
        slots_with_status.append({
            'slot': slot,
            'utilization': round(util_pct, 1),
            'status_color': status_color,
            'is_full': util_pct >= 100,
            'current_orders': order_count
        })
        
        # Find the best slot (lowest utilization, not full)
        if util_pct < min_utilization and util_pct < 90:
            min_utilization = util_pct
            best_slot = slot.id

    return render(request, 'food_stall/cart.html', {
        'cart': cart,
        'total': total,
        'time_slots': slots_with_status,
        'recommended_slot_id': best_slot
    })

@login_required
def place_order(request):
    if request.method == 'POST':
        slot_id = request.POST.get('time_slot')
        cart = request.session.get('cart', {})
        
        if not cart:
            messages.error(request, "Cart is empty.")
            return redirect('stall_list')
            
        if not slot_id:
            messages.error(request, "Please select a pickup time slot.")
            return redirect('view_cart')
            
        slot = get_object_or_404(TimeSlot, id=slot_id)
        
        # Double check capacity
        today = datetime.date.today()
        if Order.objects.filter(time_slot=slot, order_date=today).count() >= slot.max_orders:
            messages.error(request, "This time slot is full. Please choose another.")
            return redirect('view_cart')
            
        # Group items by stall (Django model technically allows one stall per order, let's keep it simple)
        # In a real app, you'd create multiple orders if items are from different stalls.
        # For this demo, we'll assume students order from one stall at a time or create multiple orders.
        
        stalls_in_cart = set(item['stall_id'] for item in cart.values())
        
        for stall_id in stalls_in_cart:
            stall = get_object_or_404(FoodStall, id=stall_id)
            stall_items = {k: v for k, v in cart.items() if v['stall_id'] == stall_id}
            
            total_amount = sum(float(v['price']) * v['quantity'] for v in stall_items.values())
            
            order = Order.objects.create(
                student=request.user,
                stall=stall,
                time_slot=slot,
                subtotal=total_amount,
                tax_amount=0.00,
                total_amount=total_amount,
                status='pending'
            )
            
            for item_id, item_data in stall_items.items():
                menu_item = get_object_or_404(MenuItem, id=item_id)
                OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=item_data['quantity'],
                    price_at_order=menu_item.price
                )
        
        request.session['cart'] = {}
        messages.success(request, "Order placed successfully! Please arrive at your selected slot.")
        return redirect('order_history')
        
    return redirect('view_cart')

@login_required
def order_history(request):
    orders = Order.objects.filter(student=request.user).order_by('-created_at')
    return render(request, 'food_stall/order_history.html', {'orders': orders})

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    # Security check: only the student or faculty/admin can view
    if request.user != order.student and request.user.user_type != 'faculty':
        messages.error(request, "Access denied.")
        return redirect('order_history')
        
    return render(request, 'food_stall/order_detail.html', {'order': order})

@login_required
def analytics(request):
    # Only faculty/admin can see analytics usually, but for demo let's allow all or check user_type
    today = datetime.date.today()
    peak_times = Order.objects.filter(order_date=today).values('time_slot__start_time', 'time_slot__end_time', 'time_slot__max_orders').annotate(count=Count('id')).order_by('time_slot__start_time')
    
    demand_by_stall = Order.objects.filter(order_date=today).values('stall__name').annotate(total_sales=Sum('total_amount')).order_by('-total_sales')
    
    # Dynamic Rush Prediction Logic
    rush_prediction = {
        'crowd_percentage': 0,
        'peak_slot': None,
        'recommendation': "No trends yet for today."
    }
    
    if peak_times:
        max_orders_in_slot = max(p['count'] for p in peak_times)
        peak_slot_data = next(p for p in peak_times if p['count'] == max_orders_in_slot)
        
        # Calculate crowd percentage based on max_orders of that slot
        max_capacity = peak_slot_data.get('time_slot__max_orders') or 50
        crowd_percentage = int((max_orders_in_slot / max_capacity) * 100)
        
        rush_prediction['crowd_percentage'] = crowd_percentage
        rush_prediction['peak_slot'] = f"{peak_slot_data['time_slot__start_time'].strftime('%I:%M %p')}"
        
        if crowd_percentage > 80:
            rush_prediction['recommendation'] = f"Warning: High demand expected at {rush_prediction['peak_slot']}. We recommend booking a different slot for faster service."
        elif crowd_percentage > 50:
            rush_prediction['recommendation'] = f"Moderate traffic expected at {rush_prediction['peak_slot']}. Planning ahead is advised."
        else:
            rush_prediction['recommendation'] = "Campus traffic is currently light. Enjoy your meal!"

    return render(request, 'food_stall/analytics.html', {
        'peak_times': peak_times,
        'demand_by_stall': demand_by_stall,
        'rush_prediction': rush_prediction
    })
