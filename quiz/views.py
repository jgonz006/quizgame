from django.shortcuts import render, redirect, get_object_or_404 
from django.contrib.auth.decorators import login_required
from .models import Question, QuizSession, UserScore, UserAnswer, Choice
from .forms import SignUpForm
from django.contrib.auth import login
from django.contrib import messages

def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # log user in after signup
            return redirect('quiz_home')  # redirect to quiz homepage or desired page
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def quiz_home(request):
    # your quiz logic here
    return render(request, 'home.html')

@login_required
def quiz_start_view(request):
    # Start a new quiz session
    quiz_session = QuizSession.objects.create(user=request.user)

    # Store quiz_session id in session for tracking
    request.session['quiz_session_id'] = quiz_session.id

    # Redirect to first question
    first_question = Question.objects.first()
    if not first_question:
        return render(request, 'no_questions.html')

    return redirect('quiz-question', question_id=first_question.id)



@login_required
def quiz_question_view(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    choices = question.choices.all()
    next_question = Question.objects.filter(id__gt=question_id).order_by('id').first()

    quiz_session_id = request.session.get('quiz_session_id', None)
    if not quiz_session_id:
        messages.error(request, "No active quiz session found. Please start a quiz.")
        return redirect('quiz-start')

    quiz_session = get_object_or_404(QuizSession, id=quiz_session_id, user=request.user)
    
    if request.method == 'POST':
        selected_choice_id = request.POST.get('choice')
        if not selected_choice_id:
            messages.error(request, "Please select an answer.")
            return redirect('quiz-question', question_id=question.id)

        selected_choice = get_object_or_404(Choice, id=selected_choice_id, question=question)

        # Save or update user's answer
        user_answer, created = UserAnswer.objects.update_or_create(
            quiz_session=quiz_session, question=question,
            defaults={'selected_choice': selected_choice})
        
        
        if next_question:
            return redirect('quiz-question', question_id=next_question.id)
        else:
            # Mark session complete and calculate score
            quiz_session.completed = True
            quiz_session.save()

            # Calculate score
            correct_answers = UserAnswer.objects.filter(
                quiz_session=quiz_session,
                selected_choice__is_correct=True).count()

            UserScore.objects.update_or_create(
            quiz_session=quiz_session,
                user=request.user,
                defaults={'score': correct_answers}
            )

            return redirect('quiz-results')

    context = {
        'question': question,
        'choices': choices,
        'next_question': next_question,
    }
    return render(request, 'question.html', context)


@login_required
def quiz_results_view(request):
    quiz_session_id = request.session.get('quiz_session_id', None)
    if not quiz_session_id:
        messages.error(request, "No quiz session found.")
        return redirect('quiz-home')

    quiz_session = get_object_or_404(QuizSession, id=quiz_session_id, user=request.user)
    user_score = get_object_or_404(UserScore, quiz_session=quiz_session)

    context = {
        'score': user_score.score,
        'total': Question.objects.count(),
    }
    return render(request, 'results.html', context)

@login_required
def quiz_history_view(request):
    # List all quiz sessions with scores for current user, ordered by date desc
    sessions = QuizSession.objects.filter(user=request.user, completed=True).order_by('-started_at')
    scores = {score.quiz_session_id: score for score in UserScore.objects.filter(quiz_session__in=sessions)}

    context = {
        'sessions': sessions,
        'scores': scores
    }
    return render(request, 'history.html', context)

@login_required
def quiz_history_detail_view(request, session_id):
    session = get_object_or_404(QuizSession, id=session_id, user=request.user)
    user_answers = UserAnswer.objects.filter(quiz_session=session).select_related('question', 'selected_choice').order_by('question__id')

    context = {
        'session': session,
        'user_answers': user_answers,
    }
    return render(request, 'history_detail.html', context)