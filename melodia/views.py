from django.shortcuts import render, redirect, redirect

def home_view(request):
    return render(request, 'home.html')

def premium_view(request):
    return render(request, 'premium.html')

def support_view(request):
    from accounts.models import SupportRequest, ReviewRating
    if request.method == 'POST':
        form_type = request.POST.get('form_type')
        if form_type == 'support':
            SupportRequest.objects.create(
                user=request.user if request.user.is_authenticated else None,
                name=request.POST.get('name', '').strip(),
                email=request.POST.get('email', '').strip(),
                topic=request.POST.get('topic', 'other'),
                message=request.POST.get('message', '').strip(),
            )
            return redirect('support')
        if form_type == 'review':
            try:
                rating = int(request.POST.get('rating', '0'))
            except (TypeError, ValueError):
                rating = 0
            if 1 <= rating <= 5 and request.POST.get('review', '').strip():
                if request.user.is_authenticated:
                    customer = getattr(request.user, 'customer_profile', None)
                    reviewer_name = (customer.full_name if customer and customer.full_name else request.user.get_full_name()) or request.user.username
                    reviewer_email = (request.user.email or (customer.email if customer else '')).strip()
                else:
                    reviewer_name = request.POST.get('name', '').strip()
                    reviewer_email = request.POST.get('email', '').strip()
                ReviewRating.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    name=reviewer_name,
                    email=reviewer_email,
                    rating=rating,
                    review=request.POST.get('review', '').strip(),
                )
            return redirect('support')
    return render(request, 'support.html')
