from django.http import HttpRequest
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Category, Ad, Comment, AdMark
from  .forms import CategoryForm, AdForm, CommentForm
from django.db.models import Count


# Assalomu alekum ustoz har xil yo'llarini sinab ko'dim men o'ylagan tizimlarda har bir kitob uchun sorov borar ekan,
# ishladi lekin keyinchalik muammo qilishi va yaxshi emasligi sababli ai maslahat so'rab raw yozdim lekin men yozgan
# SQL ni ixchami django da bor ekan tayyorr id__in bu menga kerakli SQL sorovni ichida jamlagan ekan va shuni ishlatdim !
def home(request):

    categories = Category.objects.all()

    if request.user.is_authenticated:

        user_ad_marks = request.user.my_ad_marks.values_list('ad_id', flat=True)

        if request.GET.get('ad_marks'):
            ads = Ad.objects.filter(id__in=user_ad_marks)
        else:
            ads = Ad.objects.all()

        for ad in ads:
            if ad.pk in user_ad_marks:
                ad.like = True

    else:
        ads = Ad.objects.all()

    context = {
        'categories': categories,
        'ads':ads,
        'title': "EloHub"
    }
    return render(request, 'main/home.html', context)

def category_filter(request, pk:int):
    categories = Category.objects.all()
    category = get_object_or_404(Category, pk=pk)

    # mana ustoz men o'tkan safar esimdan chiqib ketgan  edi !
    ads = category.ads.all()
    context = {
        'categories': categories,
        'ads': ads,
        'pk': pk,
        'title': category.name
    }
    return render(request, 'main/home.html', context)

def ad_detail(request, pk: int):
    ad = get_object_or_404(Ad, pk=pk)

    # annotate haqida tushunchaga ega bo'ldim judaa mukammal bo'lmasa ham lekin yaxshi tushuncha berdi !
    comments = ad.ad_comments.annotate(likes_count=Count('likes')).order_by('-likes_count', '-created_at')
    comment_count = comments.count()
    context = {
        'ad': ad,
        'title': ad.name,
        'form': CommentForm(),
        'comments': comments,
        'comment_count': comment_count,
    }
    return render(request, 'main/ad.html', context)

def ad_create(request):
    if request.user.is_staff:
        if request.method == 'POST':
            form = AdForm(data=request.POST, files=request.FILES)
            if form.is_valid():
                ad = form.save()
                return redirect('ad_detail', pk=ad.pk)
        else:
            form = AdForm()
        context = {
            'form': form,
            'title': "E'lon yaratish"
        }

        return render(request, 'main/ad_plus.html', context)
    else:
        return redirect('home')

def ad_detail_update(request, pk:int):
    if request.user.is_staff:
        ad = get_object_or_404(Ad, pk=pk)
        if request.method == 'POST':
            form = AdForm(data=request.POST, files=request.FILES, instance=ad)
            if form.is_valid():
                form.save()
                return redirect('ad_detail', pk=ad.pk)
        else:
            form = AdForm(instance=ad)
        context = {
            'form': form,
            'title': f"{ad.name}ni o'zgartirish"
        }
        return render(request, 'main/ad_plus.html', context)
    else:
        return redirect('home')


def ad_detail_delete(request, pk:int):
    if request.user.is_staff:
        ad = get_object_or_404(Ad, pk=pk)
        if request.method == 'POST':
            ad.delete()
            return redirect('home')
        context = {
            'ad': ad,
            'title': f"{ad.name}ni o'chirish"
        }
        return render(request, 'main/ad_delete.html', context)
    else:
        return redirect('home')


def category_add(request):
    if request.user.is_staff:
        if request.method == 'POST':
            form = CategoryForm(data=request.POST, files=request.FILES)
            if form.is_valid():
                category = form.save()
                return redirect('category_filter', pk=category.pk)
        else:
            form = CategoryForm()
        context = {
            'form': form,
            'title': "Category yaratish"
        }
        return render(request, 'main/category_add.html', context)
    else:
        return redirect('home')


def category_update(request, pk:int):
    if request.user.is_staff:
        category = get_object_or_404(Category, pk=pk)
        if request.method == 'POST':
            form = CategoryForm(data=request.POST, files=request.FILES, instance=category)
            if form.is_valid():
                form.save()
                return redirect('category_filter', pk=category.pk)
        else:
            form = CategoryForm(instance=category)
        context = {
            'form': form,
            'title': f"{category.name}ni o'zgartirish"
        }
        return render(request, 'main/category_add.html', context)
    else:
        return redirect('home')

def category_delete(request, pk:int):
    if request.user.is_staff:
        category = get_object_or_404(Category, pk=pk)

        if request.method == 'POST':
            category.delete()
            return redirect('home')
        context = {
            'category': category,
            'title': f"{category.name}ni o'chirish"
        }

        return render(request, 'main/category_delete.html', context)
    else:
        return redirect('home')



# _____________________ START Comment ______________________

@login_required(login_url='home')
def create_comment(request: HttpRequest, ad_id: int):
    if request.method == 'POST':
        form = CommentForm(data=request.POST)
        if form.is_valid():
            ad = get_object_or_404(Ad, id=ad_id)
            comment = form.save(commit=False)
            comment.ad = ad
            comment.user = request.user
            comment.save()
    return redirect('ad_detail', pk=ad_id)


@login_required(login_url='home')
def update_comment(request: HttpRequest, comment_id: int):
    comment = get_object_or_404(Comment, pk=comment_id)
    if comment.user == request.user:
        if request.method == 'POST':
            form = CommentForm(data=request.POST, instance=comment)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.edited = True
                comment.save()
                return redirect('ad_detail', pk=comment.ad.pk)
        else:
            form = CommentForm(instance=comment)
        context = {
            'form': form,
        }
        return render(request, 'main/update_comment.html', context)
    else:
        return redirect('home')


@login_required(login_url='home')
def delete_comment(request: HttpRequest, comment_id: int):
    comment = get_object_or_404(Comment, pk=comment_id)
    if comment.user == request.user or request.user.is_superuser:
        comment.delete()
    return redirect('ad_detail', pk=comment.ad.pk)


# Assalomu alekum ustoz qarangchi jaa unaqa mukammal masku ishlayapti 😁
@login_required(login_url='home')
def comment_like(request, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id)

    if request.user in comment.likes.all():
        comment.likes.remove(request.user)
    else:
        comment.likes.add(request.user)
    current_page = request.META.get('HTTP_REFERER', '/')
    return redirect(current_page)


# _______________________ END Comment _________________

# ======================= start admark =====================

@login_required(login_url='home')
def ad_mark(request: HttpRequest, ad_id: int):
    ad = get_object_or_404(Ad, pk=ad_id)
    ad_mark, created = AdMark.objects.get_or_create(ad=ad, user=request.user)
    if not created:
        ad_mark.delete()
    current_page = request.META.get('HTTP_REFERER', 'home')
    return redirect(current_page)


# ======================= end admark =====================