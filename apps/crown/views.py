from django.shortcuts import render


def homepage(request):
    return render(request, 'crown/index.html', context={})


def contactus(request):
    return render(request, 'crown/contact_us.html', context={})


def aboutus(request):
    return render(request, 'crown/about_us.html', context={})


def whyus(request):
    return render(request, 'crown/why_us.html', context={})
