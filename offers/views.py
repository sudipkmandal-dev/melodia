from django.shortcuts import render
from .models import Offer

def offers_view(request):
    offers=Offer.objects.filter(is_active=True).order_by('valid_until')
    return render(request,'offers.html',{'offers':offers})
