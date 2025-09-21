import json
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from datetime import datetime
from django.shortcuts import render,redirect,get_object_or_404
from django.contrib import messages
from .models import *
from .forms import *
from django.utils import *
from django.core.exceptions import MultipleObjectsReturned
import requests
from django.core.mail import send_mail
# Create your views here.
def index(request):
    return render(request,'index.html')

# user index fn
def userindex(request):
    return render(request,'userindex.html')

# student index fn
def studindex(request):
    return render(request,'studentindex.html')


def adminform(request):
    return render(request,'adminform.html')

def login(request):
    return render(request,'login.html')

def adminheader(request):
    return render(request,'adminheader.html')


def mentorindex(request):
    return render(request,'mentorindex.html')

# register for students
def registerstudent(request):
    if request.method == 'POST':
        form = studentform(request.POST)
        logform = loginform(request.POST)
        if(form.is_valid() and logform.is_valid()):
            user = logform.save(commit = False)
            user.usertype='student'
            user.save()
            studentdetails = form.save(commit = False)
            studentdetails.loginid = user
            studentdetails.save()
            messages.success(request ,"student registered")
            return redirect('login')
    else:
        form = studentform()
        logform = loginform()
    return render(request,'registration.html',{'form':form,'logform' : logform})


#registrtion for common user
def registeruser(request):
    if request.method =='POST':
        form = userform(request.POST)
        logform=loginform(request.POST)
        if(form.is_valid() and logform.is_valid()):
            user=logform.save(commit=False)
            user.usertype='common_user'
            user.save()
            userdetails = form.save(commit = False)
            userdetails.loginid=user
            userdetails.save()
            messages.success(request,'user registered')
            return redirect('login')
    else:
        form=userform()
        logform=loginform()
    return render(request,'registration.html',{'form':form,'logform':logform})


#register for mentors

def mentorregister(request):
    if request.method == 'POST':
        form = mentorsform(request.POST)
        logform =loginform(request.POST)
        if form.is_valid() and logform.is_valid():
            user = logform.save(commit=False)
            user.usertype = 'mentors'
            user.save()
            user_details = form.save(commit=False)
            user_details.loginid=user
            user_details.save()
            messages.success(request,'user registered')
            return redirect('login')
    else:
        form=mentorsform()
        logform=loginform()
    return render(request,'registration.html',{'form':form,'logform':logform})


#login code for all users
def login_view(request):
    if request.method =='POST':
        form = logincheck(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            try:
                user = Logintable.objects.get(email=email)
                if user.password == password:
                    if user.usertype =='student':
                        request.session['student_id']=user.id   #     OR   request.session.get('session_id')
                        return redirect('studindex')
                    if user.usertype =='admin':  
                        return redirect('adminform')
                    elif user.usertype=='common_user':
                         request.session['user_id']=user.id
                         return redirect('userindex')
                    if user.usertype == 'mentors' :
                         mentor = mentors.objects.get(loginid=user.id)
                         if mentor.status == 1:
                                request.session['mentor_id']=user.id
                                return redirect('mentorindex')
                    if user.usertype =='Company':
                         company = Company.objects.get(loginid=user.id)
                         if company.status == 1:
                                request.session['company_id']=user.id   #     OR   request.session.get('session_id')
                                return redirect('companyindex')
                else:
                    messages.error(request,'Invalid password')
            except Logintable.DoesNotExist:
                messages.error(request, 'user does not exist')
    else:
        form = logincheck()
    return render(request,'login.html',{'form':form})
        

#tables studentview

def studenttablesload(request):
    a = StudentRegistration.objects.all()
    return render(request,'adminstudentview.html',{'datas':a})

#tables userview
def mentorslist(request):
    id = request.session['student_id']
    d =mentorclass.objects.filter(student_id=id)
    user=get_object_or_404(Logintable,id=id)
    a=mentors.objects.all()
    return render(request,'mentorslist.html',{'datas':a,'id':user,'details':d})

# def mentorrequest(request,id):
#     mentor=get_object_or_404(mentors,id=id)
#     if request.method=='POST':
#         form= MentorRequestForm(request.POST)
#         if (form.is_valid()):
#             id1=request.session['student_id']
#             student = get_object_or_404(Logintable,id=id1)
#             class_req=form.save(commit=False)
#             class_req.Mentor_id=mentor
#             class_req.student_id=student
#             class_req.status=1
#             class_req.save()
#             messages.success(request,'you have successfully requested to join this class ')
#             return redirect('studindex')
#     else:
#         form=MentorRequestForm()
#     return render(request,'liveclass.html',{'form':form})
def mentorrequest(request, id):
    mentor = get_object_or_404(mentors, id=id)
    id1 = request.session.get('student_id')
    student = get_object_or_404(Logintable, id=id1)

    # Check if the student has already applied for this mentor
    existing_request = mentorclass.objects.filter(Mentor_id=mentor, student_id=student).first()
    
    if existing_request:
        messages.warning(request, "You have already applied for this class.")
        return render(request, 'liveclass.html', {'already_applied': True})  # Redirect with warning
    if request.method == 'POST':
        form = MentorRequestForm(request.POST)
        if form.is_valid():
            class_req = form.save(commit=False)
            class_req.Mentor_id = mentor
            class_req.student_id = student
            # class_req.status = 0  # Set the status to applied
            class_req.save()
            messages.success(request, "You have successfully requested to join this class.")
            return redirect('studindex')
    else:
        form = MentorRequestForm()

    return render(request, 'liveclass.html', {'form': form, 'already_applied': False})



def usertableload(request):
    a = userregistration.objects.all()
    return render(request,'adminusersview.html',{'datas':a})


#tables mentorview

def mentortableview(request):
    a = mentors.objects.all()
    return render(request,'adminmentor.html',{'datas':a})


def student_edit(request):
    id = request.session.get('student_id')
    print(id)
    users=get_object_or_404(Logintable,id=id)
    print(users)
    student = get_object_or_404(StudentRegistration,loginid=users)
    print(student)
    if request.method =='POST':
        form = studentform(request.POST,instance=student)
        login = loginedit(request.POST,instance=users)
        if form.is_valid() and login.is_valid():
            form.save()
            login.save()
            messages.success(request,'STUDENT DETAILS EDITED SUCCESSFULLY')
            return redirect('studindex')
    else:
        form=studentform(instance=student)
        login=loginedit(instance=users)
    return render(request,'edit.html',{'form':form,'login':login})


def user_edit(request):
    id = request.session.get('user_id')
    users=get_object_or_404(Logintable,id=id)
    common_user = get_object_or_404(userregistration,loginid=users)
    if request.method =='POST':
        form = userform(request.POST,instance=common_user)
        login = loginedit(request.POST,instance=users)
        if form.is_valid() and login.is_valid():
            form.save()
            login.save()
            messages.success(request,'USER DETAILS EDITED SUCCESSFULLY')
            return redirect('userindex')
    else:
        form=userform(instance=common_user)
        login=loginedit(instance=users)
    return render(request,'edit.html',{'form':form,'login':login})

def mentor_edit(request):
    id= request.session['mentor_id']
    users = get_object_or_404(Logintable,id=id) 
    mentor= get_object_or_404(mentors,loginid=id) 
    if request.method == 'POST':
        form = mentorsform(request.POST,instance =mentor)
        login1form=loginedit(request.POST,instance=users)
        if form.is_valid() and login1form.is_valid():
            form.save()
            login1form.save()
            messages.success(request,'Mentor details updated successfully!!!')
            return redirect('mentorindex')
    else:
        form =mentorsform(instance=mentor)
        login1form=loginedit(instance=users)
    return render(request,'mentoredit.html',{'form':form,'login':login1form})

def mentor_reject(request,id):
    mentor = get_object_or_404(mentors,id=id)
    # logindetails = get_object_or_404(Logintable,id=mentor.id)
    mentor.status=2
    mentor.save()
    # messages.success(request,'Mentor Deleted successfully!!!')
    return redirect('mentortable')

def mentor_approve(request,id):
    mentor = get_object_or_404(mentors,id=id)
    mentor.status=1
    mentor.save()
    login = mentor.loginid  # Access the related Logintable object
    subject = 'Mentor Approval Notification'
    message = f'Dear {mentor.Name},\n\nCongratulations! Your mentor account has been approved by the admin. You can now log in and start using your account.\n\nThank you!'
    from_email = 'E-Learning<nidhishchandran24@gmail.com>'  # Replace with your email address
    recipient_list = [login.email]

    send_mail(subject, message, from_email, recipient_list, fail_silently=False)

    return redirect('mentortable')

# company code


def companyindex(request):
    return render(request,'companyindex.html')                  #company index page 

def Company_register(request):                
        if request.method=='POST':
            form= Companyform(request.POST)
            logform=loginform(request.POST)                                             #company register page
            if (form.is_valid() and  logform.is_valid()):
                user=logform.save(commit=False)
                user.usertype='Company'
                user.save()
                b=form.save(commit=False)
                b.loginid=user
                b.save()
                messages.success(request,'Company registered')
                return redirect('login')
        else:
            form=Companyform()
            logform=loginform()
        return render(request,'registration.html',{'form':form,'logform':logform})

def CompanyEdit(request):
    id= request.session['company_id']
    users = get_object_or_404(Logintable,id=id)                                     #company profile edit
    company = get_object_or_404(Company,loginid=id) 
    if request.method == 'POST':
        form = Companyform(request.POST,instance =company)
        logform=loginedit(request.POST,instance=users)
        if form.is_valid() and logform.is_valid():
            form.save()
            logform.save()
            messages.success(request,'Company details updated successfully!!!')
            return redirect('mentorindexpage')
    else:
        form = Companyform(instance=company)
        logform=loginedit(instance=users)
        return render(request,'edit.html',{'form':form,'login':logform})
    

def companytableview(request):                                                          #company table view by admin
    a = Company.objects.all()
    return render(request,'admincompany.html',{'datas':a})

def company_approve(request,id):
    companydetails = get_object_or_404(Company,id=id)                                       #company approved by admin
    companydetails.status=1
    companydetails.save()
    return redirect('companytable')

def company_reject(request,id):
    companydetails = get_object_or_404(Company,id=id)                                           #company rejected by company
    companydetails.status=2
    companydetails.save()
    return redirect('companytable')



# job management in Skillnest



def Job_Upload(request):                
        if request.method == 'POST':                                    #job upload by company
            form= Jobform(request.POST)
            if (form.is_valid()):
                id = request.session['company_id']
                users = get_object_or_404(Logintable,id=id) 
                company = get_object_or_404(Company,loginid=users) 
                job_des = form.save(commit = False)
                job_des.Company_id = company
                job_des.save()
                messages.success(request,'Job Uploaded....!')
                return redirect('job_upload')
        else:
            form = Jobform()
        return render(request,'job_upload.html',{'form':form})



def JobCompanyView(request):                                                        #job viewed by the company 
     id= request.session['company_id']
     a=get_object_or_404(Company,loginid=id)
     b=Job.objects.filter(Company_id=a)
     return render(request,'jobcompanyview.html',{'datas':b})


def Applicants_approvedview(request,id):                                                          #job approved candidates
       d =Jobapplication.objects.filter(Job_id=id)
       return render(request,'jobsortlist.html',{'datas':d})

def Job_Edit(request,id):                                                           #job edit by the company
     jobdes =  get_object_or_404(Job,id=id)
     if request.method == 'POST':
        form = Jobform(request.POST,instance =jobdes)
        if form.is_valid():
            form.save()
            messages.success(request,'Job details updated successfully!!!')
            return redirect('job_company')
     else:
        form = Jobform(instance=jobdes)
        return render(request,'edit.html',{'form':form})
     
def Jobapply(request,id):
    jobdes =  get_object_or_404(Job,id=id)                                  #job apply by users
    if request.method == 'POST':
        form= Jobapplications(request.POST, request.FILES)
        if (form.is_valid()):
            id = request.session['student_id']
            users = get_object_or_404(Logintable,id=id) 
            job_App = form.save(commit = False)
            job_App.Job_id = jobdes
            job_App.loginid = users
            job_App.save()
            messages.success(request,'Job Applied....!')
            return redirect('job_view')
    else:
        form = Jobapplications()
    return render(request,'jobapply.html',{'form':form})


def Jobapplicationview(request):                                       #job applicant view by company
    id = request.session['company_id']
    users = get_object_or_404(Logintable,id=id) 
    company = get_object_or_404(Company,loginid=users)
    applicants = Jobapplication.objects.filter(Job_id__Company_id=company)
    return render(request,'jobapplicationcompany.html',{'datas':applicants})
     

def Job_approve(request,id):                                                #job applicant request approved by company
    applicant = get_object_or_404(Jobapplication,id=id)
    applicant.status=1
    applicant.save()
    return redirect('Jobapplicationview')

def Job_reject(request,id):                                                 #job applicant request rejected by company
    applicant = get_object_or_404(Jobapplication,id=id)
    applicant.status=2
    applicant.save()
    return redirect('Jobapplicationview')


def Job_View(request):                                                       #job viewed by user               
    a = Job.objects.all()
    return render(request,'job_view.html',{'datas':a})


def Job_status(request):
    id = request.session['user_id']                                                         #job application status
    user = get_object_or_404(Logintable,id=id)
    a = Jobapplication.objects.all()
    return render(request,'jobstatus.html',{'datas':a,'id':user})



def Jobinterview(request):                                                        #job viewed by the company 
     id= request.session['company_id']
     a=get_object_or_404(Company,loginid=id)
     b=Job.objects.filter(Company_id=a)
     return render(request,'jobinterview.html',{'datas':b})


# def interview(request):
#     if request.method =='POST':
#         form = Interviewform(request.POST)
#         if(form.is_valid()):
#             interview_post = form.save(commit = False)
#             interview_post.save()
            
#             messages.SUCCESS(request,'Job interview details uploaded')
#             return redirect('Jobapplicationview')
#         else:
#             form = Interviewform()
#         return render(request,'interview.html',{'form':form})


#user logout for all type of user

def logout_user(request):
    request.session.flush()
    return redirect('login')







#student details mentor view

def students_applied_for_mentorclass(request):
    mentor_id = request.session['mentor_id']
    mentor = mentors.objects.get(loginid=mentor_id)
    applied_students = mentorclass.objects.filter(Mentor_id=mentor).select_related('student_id__student')
    return render(request, 'mentorstudentlist.html', {'students': applied_students})


# student requested for class approved or rejected by  mentor

def Student_approve_by_mentor(request,id):
    student1 = get_object_or_404(mentorclass,id=id)
    student1.status=1
    student1.save()
    return redirect('students_applied_for_mentorclass')


def Student_reject_by_mentor(request,id):
    student1 = get_object_or_404(mentorclass,id=id)
    student1.status=2
    student1.save()
    return redirect('students_applied_for_mentorclass')

#user seeing the mentors in the app


def class_status(request):
    id = request.session['student_id']
    user = get_object_or_404(Logintable,id=id)
    a = mentorclass.objects.all()
    return render(request,'studentclassstatus.html',{'datas':a,'id':user})

#student cancel class pending request

def cancel_pending_class(request,id):
    student = get_object_or_404(mentorclass,id=id)
    student.delete()
    return redirect('class_status')
    

#video coference code 

# def videoconference(request,id):
#     student = get_object_or_404(mentorclass,Mentor_id=id)

#     return render(request,'videoconference.html',{'id':student})



def videoconference(request, id):
    try:
        mentor_class_instances = mentorclass.objects.filter(Mentor_id=id)
        if mentor_class_instances.exists():
            mentor_class_instance = mentor_class_instances.first() 
        else:
            return render(request, 'error.html', {'message': 'No mentor classes found for this mentor.'})
    except MultipleObjectsReturned:
        return render(request, 'error.html', {'message': 'Multiple mentor classes found for this mentor.'})
    mentor = mentor_class_instance.Mentor_id
    return render(request, 'videoconference.html', {'mentor_class': mentor_class_instance, 'mentor': mentor})

# def enrollstudent(request,id):
#     stud = get_object_or_404(mentorclass,id=id)

# @csrf_exempt
# def save_url(request,id):
#     if request.method == 'POST':
#         data = json.loads(request.body)
#         url =data.get('url')

#         if url:
#             student = get_object_or_404(mentorclass,id=id)
#             student.url = url
#             student.save()
            
#             return JsonResponse({'success': True, 'message': 'URL saved successfully'})

#         return JsonResponse({'success': False, 'message': 'No URL provided'}, status=400)

#     return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)



# @csrf_exempt
# def save_url(request, id):
#     # print(id)
#     if request.method == 'POST':
#         data = json.loads(request.body)
#         url = data.get('url')

#         if url:
#             try:
#                 # Check if mentorclass with the given ID exists
#                 mentor = get_object_or_404(mentors,id=id)
#                 # print(mentor)
#                 student = mentorclass.objects.filter(Mentor_id=mentor,status=1)
#                 # print(student)
#                 student.url = url
#                 student.save()
                
#                 print(f"URL saved successfully for mentorclass with id {id}. URL: {url}")
#                 return JsonResponse({'success': True, 'message': 'URL saved successfully'})

#             except Exception as e:
#                 print(f"Error saving URL: {e}")
#                 return JsonResponse({'success': False, 'message': 'Error saving URL'}, status=500)

#         return JsonResponse({'success': False, 'message': 'No URL provided'}, status=400)

#     return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

@csrf_exempt
def save_url(request, mentor_id): 
    if request.method == 'POST':
        data = json.loads(request.body)
        url = data.get('url')

        if url:
            try:
                mentor = get_object_or_404(mentors, id=mentor_id)

                mentorclasses = mentorclass.objects.filter(Mentor_id=mentor)

                if mentorclasses.exists():
                    mentorclasses.update(url=url)

                    print(f"URL saved successfully for mentorclass with mentor_id {mentor_id}. URL: {url}")
                    return JsonResponse({'success': True, 'message': 'URL updated successfully'})

                else:
                    print(f"No mentorclass found for mentor with id {mentor_id}.")
                    return JsonResponse({'success': False, 'message': f"No mentorclass found for mentor {mentor_id}"}, status=404)

            except Exception as e:
                print(f"Error saving URL: {e}")
                return JsonResponse({'success': False, 'message': 'Error saving URL'}, status=500)

        return JsonResponse({'success': False, 'message': 'No URL provided'}, status=400)

    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)


#Tutorial Full code


def Tutorial_upload(request):                              
    if request.method == 'POST':
        form = Videouploadform(request.POST, request.FILES)
        if form.is_valid():
            id = request.session['mentor_id']
            Mentor = get_object_or_404(Logintable, id=id)
            Tutorial = form.save(commit=False)
            Tutorial.Mentor_id = Mentor
            # print("Selected category:", form.cleaned_data['category'])  # Debug
            Tutorial.save()
            messages.success(request, 'Tutorial Uploaded....!')
            return redirect('tutorialview')
    else:
        form = Videouploadform()
    return render(request, 'tutorialupload.html', {'form': form})




def Tutorial_view(request):
    id = request.session['mentor_id']
    mentor = get_object_or_404(Logintable, id=id)
    Tutorial_des = Mentortutorials.objects.filter(Mentor_id=mentor)
    return render(request, 'tutorial_view.html', {'datas': Tutorial_des})


def Delete_tutorials(request,id):
    Tutorial_des = get_object_or_404(Mentortutorials,id=id)
    Tutorial_des.delete()
    return redirect('tutorialview')

def Edit_tutorials(request,id):
    Tutorial_des = get_object_or_404(Mentortutorials,id=id)
    if request.method == 'POST':
        form = Videouploadform(request.POST, request.FILES ,instance = Tutorial_des)
        if form.is_valid():
            form.save()
            messages.success(request,'Tutorial details updated successfully!!!')
            return redirect('tutorialview')
    else:
        form = Videouploadform(instance = Tutorial_des)
    return render(request,'tutorial_edit.html',{'form':form})

def Student_tutorial_view(request):
    a = Mentortutorials.objects.all()
    return render(request,'student_tutorial_view.html',{'datas':a})


def interview_Upload(request, id):
    job = get_object_or_404(Job, id=id)   
    if request.method == 'POST':  
        form = interviewform(request.POST)
        if form.is_valid():
            company_id = request.session['company_id']
            users = get_object_or_404(Logintable, id=company_id) 
            company = get_object_or_404(Company, loginid=users)
            
            invew_des = form.save(commit=False)
            invew_des.applied_jobid = job
            invew_des.company_id = company
            
            # Set venue to None explicitly if the mode is Online
            if invew_des.mode == 1:  
                invew_des.venue = None
            
            invew_des.save()
            return redirect('companyindex')
    else:
        form = interviewform()
    
    return render(request, 'interviewupload.html', {'form': form})
import json
import requests
from django.shortcuts import render
from django.http import JsonResponse
from django.conf import settings

API_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
NEMOTRON_API_KEY = settings.NEMOTRON_API_KEY  # Store this in settings.py

HEADERS = {
    "Authorization": f"Bearer {NEMOTRON_API_KEY}",
    "Content-Type": "application/json"
}

CATEGORIES = ["AI", "Blockchain", "Web Development", "Economics", "Business"]

import requests
import json
from django.conf import settings
import time
import requests

# def fetch_questions(category):
#     api_url = "https://integrate.api.nvidia.com/v1/chat/completions"
#     headers = {
#         "Authorization": f"Bearer {settings.NEMOTRON_API_KEY}",
#         "Content-Type": "application/json"
#     }
#     prompt = f"Generate 5 multiple-choice questions about {category}"

#     payload = {
#         "model": "nvidia/llama-3.1-nemotron-70b-instruct",
#         "messages": [{"role": "user", "content": prompt}],
#         "temperature": 0.5,
#         "top_p": 1,
#         "max_tokens": 1024,
#         "stream": False
#     }

#     for attempt in range(3):  # Retry up to 3 times
#         response = requests.post(api_url, json=payload, headers=headers)

#         if response.status_code == 200:
#             return response.json()
#         elif response.status_code == 429:
#             print("Rate limit reached. Retrying in 5 seconds...")
#             time.sleep(5)  # Wait for 5 seconds before retrying
#         else:
#             print("API Error:", response.status_code, response.text)
#             return {"error": "Request failed"}

#     return {"error": "Too many requests, please try again later."}
# import json
# import requests
# from django.http import JsonResponse
# from django.conf import settings

# CATEGORIES = ["AI", "Blockchain", "Web Development", "Economics", "Business"]

# def fetch_questions(categories):
#     api_url = "https://integrate.api.nvidia.com/v1/chat/completions"
#     headers = {
#         "Authorization": f"Bearer {settings.NEMOTRON_API_KEY}",
#         "Content-Type": "application/json"
#     }
#     prompt = f"Generate 5 multiple-choice questions for these topics: {', '.join(categories)}."

#     payload = {
#         "model": "nvidia/llama-3.1-nemotron-70b-instruct",
#         "messages": [{"role": "user", "content": prompt}],
#         "temperature": 0.5,
#         "top_p": 1,
#         "max_tokens": 1024,
#         "stream": False
#     }

#     response = requests.post(api_url, json=payload, headers=headers)
    
#     if response.status_code == 200:
#         data = response.json()
#         if "choices" in data:
#             return [{"question_text": choice["message"]["content"], "choices": ["A", "B", "C", "D"]} for choice in data["choices"]]
#         return {"error": "Unexpected response format"}
    
#     return {"error": response.text}
# def coursesuggest(request):
#     if request.method == "GET":
#         return render(request, "coursesuggest.html")  # Load the HTML page

#     elif request.method == "POST":
#         try:
#             user_answers = json.loads(request.body)
#             scores = {
#                 category: sum(1 for q in user_answers.get(category, []) if q.get('answer') == q.get('correct_answer'))
#                 for category in CATEGORIES
#             }
#             best_category = max(scores, key=scores.get, default=None)

#             course_recommendation = {
#                 "AI": "Advanced AI & Machine Learning",
#                 "Blockchain": "Blockchain Development Bootcamp",
#                 "Web Development": "Full-Stack Web Development",
#                 "Economics": "Micro & Macro Economics",
#                 "Business": "Business Strategy & Management"
#             }.get(best_category, "General Course")

#             return JsonResponse({"scores": scores, "recommended_course": course_recommendation})
#         except Exception as e:
#             return JsonResponse({"error": str(e)}, status=400)

#     return JsonResponse({"error": "Invalid request method"}, status=400)
# from django.shortcuts import render
# import requests
# from django.conf import settings
# from django.http import JsonResponse

# CATEGORIES = ["AI", "Blockchain", "Web Development", "Economics", "Business"]

# def fetch_questions(categories):
#     api_url = "https://integrate.api.nvidia.com/v1/chat/completions"
#     headers = {
#         "Authorization": f"Bearer {settings.NEMOTRON_API_KEY}",
#         "Content-Type": "application/json"
#     }
#     prompt = f"Generate 5 multiple-choice questions for these topics: {', '.join(categories)}. Provide correct answers too."

#     payload = {
#         "model": "nvidia/llama-3.1-nemotron-70b-instruct",
#         "messages": [{"role": "user", "content": prompt}],
#         "temperature": 0.5,
#         "top_p": 1,
#         "max_tokens": 1024,
#         "stream": False
#     }

#     response = requests.post(api_url, json=payload, headers=headers)

#     if response.status_code == 200:
#         data = response.json()
#         if "choices" in data:
#             questions = []
#             correct_answers = {}
#             for choice in data["choices"]:
#                 question_text = choice["message"]["content"]
#                 question_parts = question_text.strip().split("\n")
#                 if len(question_parts) >= 6:
#                     q_id = f"q{len(questions) + 1}"
#                     questions.append({
#                         "id": q_id,
#                         "question_text": question_parts[0],
#                         "choices": question_parts[1:5]
#                     })
#                     correct_answers[q_id] = question_parts[5].strip()  # e.g., "Correct Answer: C"
#             return questions, correct_answers
#     return [], {}

# def coursesuggest(request):
#     if request.method == "GET":
#         questions_data = {}
#         correct_answers = {}
#         question_counter = 1

#         for category in CATEGORIES:
#             questions, answers = fetch_questions([category])
#             for q in questions:
#                 q_id = f"q{question_counter}"
#                 q["id"] = q_id
#                 question_counter += 1
#                 correct_answers[q_id] = answers.get(q["id"], "")
#             questions_data[category] = questions

#         request.session['correct_answers'] = correct_answers
#         return render(request, "quiz.html", {"questions": questions_data})

#     elif request.method == "POST":
#         user_answers = request.POST.dict()
#         correct_answers = request.session.get('correct_answers', {})

#         scores = {category: 0 for category in CATEGORIES}
#         category_map = {}

#         q_index = 1
#         for category in CATEGORIES:
#             for i in range(5):  
#                 q_id = f"q{q_index}"
#                 category_map[q_id] = category
#                 q_index += 1

#         for q_id, user_answer in user_answers.items():
#             correct = correct_answers.get(q_id, "")
#             if correct.lower().strip() == user_answer.lower().strip():
#                 category = category_map.get(q_id)
#                 if category:
#                     scores[category] += 1

#         return JsonResponse({"scores": scores})

from django.shortcuts import render
import requests
from django.conf import settings
from django.http import JsonResponse

CATEGORIES = ["AI", "Blockchain", "Web Development", "Economics", "Business"]

# def fetch_questions(categories):
#     api_url = "https://integrate.api.nvidia.com/v1/chat/completions"
#     headers = {
#         "Authorization": f"Bearer {settings.NEMOTRON_API_KEY}",
#         "Content-Type": "application/json"
#     }
#     prompt = f"Generate 5 multiple-choice questions for these topics: {', '.join(categories)}. Provide correct answers too."

#     payload = {
#         "model": "nvidia/llama-3.1-nemotron-70b-instruct",
#         "messages": [{"role": "user", "content": prompt}],
#         "temperature": 0.5,
#         "top_p": 1,
#         "max_tokens": 1024,
#         "stream": False
#     }

#     response = requests.post(api_url, json=payload, headers=headers)

#     if response.status_code == 200:
#         data = response.json()
#         if "choices" in data:
#             questions = []
#             correct_answers = {}
#             for choice in data["choices"]:
#                 question_text = choice["message"]["content"]
#                 question_parts = question_text.strip().split("\n")
#                 if len(question_parts) >= 6:
#                     q_id = f"q{len(questions) + 1}"
#                     questions.append({
#                         "id": q_id,
#                         "question_text": question_parts[0],
#                         "choices": question_parts[1:5]
#                     })
#                     correct_answers[q_id] = question_parts[5].replace("Correct Answer: ", "").strip()
#             return questions, correct_answers
#     return [], {}
import re

# def fetch_questions(categories):
#     api_url = "https://integrate.api.nvidia.com/v1/chat/completions"
#     headers = {
#         "Authorization": f"Bearer {settings.NEMOTRON_API_KEY}",
#         "Content-Type": "application/json"
#     }
#     prompt = f"Generate 5 multiple-choice questions for these topics: {', '.join(categories)}. Provide four options (A-D) and specify the correct answer clearly as 'Correct Answer: X'."

#     payload = {
#         "model": "nvidia/llama-3.1-nemotron-70b-instruct",
#         "messages": [{"role": "user", "content": prompt}],
#         "temperature": 0.5,
#         "top_p": 1,
#         "max_tokens": 1024,
#         "stream": False
#     }

#     response = requests.post(api_url, json=payload, headers=headers)

#     if response.status_code == 200:
#         data = response.json()
#         if "choices" in data:
#             questions = []
#             correct_answers = {}
#             for choice in data["choices"]:
#                 raw_text = choice["message"]["content"]
#                 question_blocks = re.split(r"\*\*Question \d+:.*?\*\*", raw_text)[1:]  # Skip the heading
#                 question_titles = re.findall(r"\*\*Question \d+:(.*?)\*\*", raw_text)

#                 for i, block in enumerate(question_blocks):
#                     lines = block.strip().split("\n")
#                     lines = [line.strip() for line in lines if line.strip()]

#                     question_title = question_titles[i].strip() if i < len(question_titles) else ""
#                     question_text = lines[0]
#                     options = [line for line in lines[1:4] if re.match(r"[A-C]\)", line)]
#                     correct_line = next((line for line in lines if "Correct Answer" in line), "")
#                     correct_letter = correct_line.split(":")[-1].strip() if "Correct Answer" in correct_line else ""

#                     q_id = f"q{len(questions) + 1}"
#                     questions.append({
#                         "id": q_id,
#                         "question_text": f"{question_title} - {question_text}",
#                         "choices": options
#                     })
#                     correct_answers[q_id] = correct_letter

#             return questions, correct_answers

#     return [], {}
def fetch_questions(categories):
    api_url = "https://integrate.api.nvidia.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.NEMOTRON_API_KEY}",
        "Content-Type": "application/json"
    }
    # Updated prompt to specify 3 options (A-C)
    prompt = f"Generate 5 multiple-choice questions for these topics: {', '.join(categories)}. Provide THREE options (A-C) and specify the correct answer clearly as 'Correct Answer: X'."

    payload = {
        "model": "nvidia/llama-3.1-nemotron-70b-instruct",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.5,
        "top_p": 1,
        "max_tokens": 1024,
        "stream": False
    }

    response = requests.post(api_url, json=payload, headers=headers)

    if response.status_code == 200:
        data = response.json()
        if "choices" in data:
            questions = []
            correct_answers = {}
            for choice in data["choices"]:
                raw_text = choice["message"]["content"]
                question_blocks = re.split(r"\*\*Question \d+:.*?\*\*", raw_text)[1:]  # Skip the heading
                question_titles = re.findall(r"\*\*Question \d+:(.*?)\*\*", raw_text)

                for i, block in enumerate(question_blocks):
                    lines = block.strip().split("\n")
                    lines = [line.strip() for line in lines if line.strip()]

                    question_title = question_titles[i].strip() if i < len(question_titles) else ""
                    question_text = lines[0]
                    
                    # Modified option parsing logic
                    options = []
                    for line in lines[1:]:  # Skip question text
                        if re.match(r"^[A-C]\)", line):  # Strict match for A-C
                            options.append(line)
                        if len(options) == 3:  # Stop after 3 valid options
                            break
                    
                    # Correct answer extraction
                    correct_line = next((line for line in lines if "Correct Answer" in line), "")
                    correct_letter = re.search(r"([A-C])", correct_line).group(1) if "Correct Answer" in correct_line else ""

                    q_id = f"q{len(questions) + 1}"
                    questions.append({
                        "id": q_id,
                        "question_text": f"{question_title} - {question_text}",
                        "choices": options
                    })
                    correct_answers[q_id] = correct_letter

            return questions, correct_answers

    return [], {}

def coursesuggest(request):
    if request.method == "GET":
        questions_data = {}
        correct_answers = {}
        category_map = {}
        question_counter = 1

        for category in CATEGORIES:
            questions, answers = fetch_questions([category])
            for q in questions:
                q_id = f"q{question_counter}"
                q["id"] = q_id

                # remember which category this question belongs to
                category_map[q_id] = category

                correct_answers[q_id] = answers.get(q_id, "")
                question_counter += 1

            questions_data[category] = questions

        # store both maps in session
        request.session['correct_answers'] = correct_answers
        request.session['category_map'] = category_map

        return render(request, "quiz.html", {"questions": questions_data})
    
    elif request.method == "POST":
        
        user_answers   = dict(request.POST)
        correct_answers = request.session.get("correct_answers", {})
        category_map    = request.session.get("category_map", {})

        # initialize counts
        category_scores = {cat: 0 for cat in CATEGORIES}
        total_questions = {cat: 0 for cat in CATEGORIES}

        results = []

        for q_id, answer_list in user_answers.items():
            if not q_id.startswith("q"):  # skip CSRF token, etc.
                continue

            user_ans = answer_list[0].strip().upper()
            correct   = correct_answers.get(q_id, "")
            match     = re.search(r"([A-C])", correct)
            correct_letter = match.group(1) if match else ""

            is_correct = (user_ans == correct_letter)
            cat = category_map.get(q_id)
            if cat:
                total_questions[cat] += 1
                if is_correct:
                    category_scores[cat] += 1

            results.append({
                "q_id": q_id,
                "user_answer": user_ans,
                "correct_answer": correct_letter,
                "is_correct": is_correct,
                "category": cat,
            })

        # find category/categories with highest score
        max_score = max(category_scores.values()) if category_scores else 0
        top_categories = [
            cat for cat, sc in category_scores.items() if sc == max_score
        ]
        recommended_tutorials = Mentortutorials.objects.filter(CATEGORIES__in=top_categories).order_by('-Current_date')

        return render(request, "quiz_result.html", {
            "results": results,
            "category_scores": category_scores,
            "top_categories": top_categories,
            "max_score": max_score,
            "recommended_tutorials": recommended_tutorials,

        })
