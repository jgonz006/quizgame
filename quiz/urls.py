from django.urls import path
from .views import signup_view, quiz_home, quiz_start_view, quiz_question_view, quiz_results_view, quiz_history_view, quiz_history_detail_view
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('', quiz_home, name='quiz_home'),
    path('signup/', signup_view, name='signup'),
    path('quiz/start/', quiz_start_view, name='quiz-start'),
    path('quiz/question/<int:question_id>/', quiz_question_view, name='quiz-question'),
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    path('quiz/results/', quiz_results_view, name='quiz-results'),
    path('quiz/history/', quiz_history_view, name='quiz-history'),
    path('quiz/history/<int:session_id>/', quiz_history_detail_view, name='quiz-history-detail'),
]