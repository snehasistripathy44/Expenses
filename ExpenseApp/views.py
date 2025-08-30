from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import status
from .models import *
import json
from .serializers import *
from .pagination import *
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.contrib.auth.models import User
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from .authentication import CustomAuthentication
from django.db.models import Q
import jwt
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, NotFound

# Create your views here.




class AuthValidation(viewsets.ModelViewSet):
        serializer_class = UserSerializer
        # pagination_class = CustumPagination
        def register(self,request):
           
            serializer = UserSerializer(data = request.data)
            if serializer.is_valid(raise_exception=True):
                user = serializer.save()

            refresh = RefreshToken.for_user(user)

            # Re-serialize the saved user to show correct response
            user_data = UserSerializer(user).data
            

            return Response({
                "user": user_data,
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        
class Expenses(viewsets.ModelViewSet):
    authentication_classes = [CustomAuthentication]
    pagination_class = CustumPagination
    def create(self,request):
        
        try:
            User_data = CustomAuthentication.authenticate(self,request)
            payload = request.data
            payload["user"] = User_data[0]["id"]

            esiri = ExpenseSerializer(data = payload)
            if esiri.is_valid():
                esiri.save()

                return Response(esiri.data,status=status.HTTP_200_OK)
            else:
                return Response(esiri.errors,status=status.HTTP_400_BAD_REQUEST)
        except jwt.ExpiredSignatureError as e:
            return Response({"status":401,"msg":"token expired"},status=status.HTTP_401_UNAUTHORIZED)
        except jwt.InvalidSignatureError as e:
            return Response({"status":401,"msg":"invalid token"},status=status.HTTP_401_UNAUTHORIZED)
        except AttributeError as e:
            return Response({"status":502,"msg":print(e)},status=status.HTTP_502_BAD_GATEWAY)
        except Exception as e:
            return Response({"status":500,"msg":"error"},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    def list(self,request):
        try:
            User_data = CustomAuthentication.authenticate(self,request)
            """
            - Default: return all expenses for the logged-in user, ordered by latest.
            - Filters (optional):
            * startDate → expenses from that date onwards
            * endDate   → must be used with startDate
            * category  → optional with/without date filter
            """
            print(User_data)
            queryset = Expense.objects.filter(user = User_data[0]["id"]).order_by("-date")

            start_date = self.request.query_params.get("startDate")
            end_date = self.request.query_params.get("endDate")
            category = self.request.query_params.get("category")

            # # Date filter
            if start_date and end_date:
                queryset = queryset.filter(date__range=[start_date, end_date])
            elif start_date:
                queryset = queryset.filter(date__gte=start_date)

            # Category filter
            if category:
                queryset = queryset.filter(category=category)
            #     print(queryset)

            page = self.paginate_queryset(queryset)
            if page is not None:
                serializer = ExpenseSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        except jwt.ExpiredSignatureError as e:
            return Response({"status":401,"msg":"token expired"},status=status.HTTP_401_UNAUTHORIZED)
        except jwt.InvalidSignatureError as e:
            return Response({"status":401,"msg":"invalid token"},status=status.HTTP_401_UNAUTHORIZED)
        except AttributeError as e:
            return Response({"status":502,"msg":print(e)},status=status.HTTP_502_BAD_GATEWAY)
        except Exception as e:
            return Response({"status":500,"msg":"error"},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

    def update(self,request,pk):
        try:
            user_data = CustomAuthentication.authenticate(self,request)
            data = request.data
            expense = Expense.objects.get(id = pk)

            # 3. Check ownership
            # If the user making the request is the same as the user who created the expense, update it.
            # Otherwise, raise an authentication/permission error.

            if expense.user.username != user_data[0]["username"]:
                raise PermissionDenied(detail="You do not have permission to delete this expense.")
            
            esiri = ExpenseSerializer(expense,data = data,partial = True)
            if esiri.is_valid():
                esiri.save()
                return Response(esiri.data,status=status.HTTP_202_ACCEPTED)
            else:
                return Response(esiri.errors,status=status.HTTP_400_BAD_REQUEST)
        except Expense.DoesNotExist:
            return Response({"error": "Expense not found"},status=status.HTTP_404_NOT_FOUND)
        except jwt.ExpiredSignatureError as e:
            return Response({"status":401,"msg":"token expired"},status=status.HTTP_401_UNAUTHORIZED)
        except jwt.InvalidSignatureError as e:
            return Response({"status":401,"msg":"invalid token"},status=status.HTTP_401_UNAUTHORIZED)
        except AttributeError as e:
            return Response({"status":502,"msg":print(e)},status=status.HTTP_502_BAD_GATEWAY)
        # except Exception as e:
        #     return Response({"status":500,"msg":"error"},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self,request,pk):

        try:
            user_data = CustomAuthentication.authenticate(self,request)
            expense = Expense.objects.get(pk=pk)

            # 3. Check ownership
            # If the user making the request is the same as the user who created the expense, delete it.
            # Otherwise, raise an authentication/permission error.


            if expense.user.username != user_data[0]["username"]:
                raise PermissionDenied(detail="You do not have permission to delete this expense.")
            
            expense.delete()

            return Response(status=status.HTTP_204_NO_CONTENT)
        except Expense.DoesNotExist:
            return Response({"error": "Expense not found"},status=status.HTTP_404_NOT_FOUND)
        except jwt.ExpiredSignatureError as e:
            return Response({"status":401,"msg":"token expired"},status=status.HTTP_401_UNAUTHORIZED)
        except jwt.InvalidSignatureError as e:
            return Response({"status":401,"msg":"invalid token"},status=status.HTTP_401_UNAUTHORIZED)
        except AttributeError as e:
            return Response({"status":502,"msg":print(e)},status=status.HTTP_502_BAD_GATEWAY)
        except Exception as e:
            return Response({"status":500,"msg":"error"},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

    def month_summery(self,request):
        try:
            user_data = CustomAuthentication.authenticate(self,request)
            queryset = (
                Expense.objects.filter(user=user_data[0]["id"])
                .annotate(month=TruncMonth("date"))
                .values("month", "category")
                .annotate(total=Sum("amount"))
                .order_by("-month", "category")
            )

            # Format nicely: { "YYYY-MM": { "Category1": total, "Category2": total, ... } }
            summary = {}
            for row in queryset:
                month = row["month"].strftime("%Y-%m")
                category = row["category"]
                total = row["total"]

                if month not in summary:
                    summary[month] = {}
                summary[month][category] = float(total)

            return Response(summary,status=status.HTTP_200_OK)
    
        except Expense.DoesNotExist:
            return Response({"error": "Expense not found"},status=status.HTTP_404_NOT_FOUND)
        except jwt.ExpiredSignatureError as e:
            return Response({"status":401,"msg":"token expired"},status=status.HTTP_401_UNAUTHORIZED)
        except jwt.InvalidSignatureError as e:
            return Response({"status":401,"msg":"invalid token"},status=status.HTTP_401_UNAUTHORIZED)
        except AttributeError as e:
            return Response({"status":502,"msg":print(e)},status=status.HTTP_502_BAD_GATEWAY)
        except Exception as e:
            return Response({"status":500,"msg":"error"},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
         
