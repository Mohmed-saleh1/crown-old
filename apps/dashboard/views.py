from django.shortcuts import render


def homepage(request):
    return render(request, 'dashbaord/index.html', context={})
