from django.urls import path

from .views import (home, category_filter, ad_detail,
                    ad_create, ad_detail_update, ad_detail_delete,
                    category_add, category_update, category_delete,
                    create_comment, update_comment, delete_comment,
                    ad_mark, comment_like,)

urlpatterns = [
    path('', home, name='home'),
    path('ad_detail/<int:pk>/', ad_detail, name='ad_detail'),
    path('ad_detail_add/', ad_create, name='ad_plus'),
    path('ad_detail/<int:pk>/update/', ad_detail_update, name='ad_update'),
    path('ad_detail/<int:pk>/delete/', ad_detail_delete, name='ad_delete'),
    path('category/<int:pk>/', category_filter, name='category_filter'),
    path('add/category/', category_add, name='add_category'),
    path('category/<int:pk>/update/', category_update, name='category_update'),
    path('category/<int:pk>/delete/', category_delete, name='category_delete'),
    path('create_comment/<ad_id>/', create_comment, name='create_comment'),
    path('update_comment/<comment_id>/', update_comment, name='update_comment'),
    path('delete_comment/<comment_id>/', delete_comment, name='delete_comment'),
    path('ad_mark/<ad_id>/', ad_mark, name='ad_mark'),
    path('comment_like/<comment_id>/', comment_like, name='comment_like'),

]