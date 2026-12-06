from django.urls import path
from users import views

urlpatterns = [
    # path('loginuser',views.loginuser,name='loginuser'),
    path('/signin',views.signin,name='signin'),
    path('adminsignin',views.adminsignin,name='adminsignin'),
    path('devsignin',views.devsignin,name='devsignin'),
    path('tlsignin',views.tlsignin,name='tlsignin'),
    path('loginuser',views.loginuser,name='loginuser'),
    path('logoutuser',views.logoutuser,name='logoutuser'),
    path('useredit/<int:k>',views.useredit,name='useredit'),
    path('load_approve_count',views.load_approve_count,name='load_approve_count'),
    path('approve<int:k>',views.approve,name='approve'),
    path('disapprove<int:k>',views.disapprove,name='disapprove'),
    path('editdev<int:k>',views.editdev,name='editdev'),
    path('deleteuser<int:k>',views.deleteuser,name='deleteuser'),
    path('promote/<int:k>',views.promote,name='promote'),
    path('demote/<int:k>',views.demote,name='demote'),
    path('edit_tl_profile<int:k>',views.edit_tl_profile,name='edit_tl_profile'),    
    path('resetpassword',views.resetpassword,name='resetpassword'),
    path('delete_notification<int:k>',views.delete_notification,name='delete_notification')
]