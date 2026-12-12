from django.shortcuts import render
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import*
from .models import *
from .serializers import *
from .permissions import *
from rest_framework.serializers import ValidationError
from rest_framework.viewsets import ModelViewSet,ViewSet,ReadOnlyModelViewSet
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db.models import Sum
from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.response import Response


class RegisterView(CreateAPIView):

    authentication_classes=[TokenAuthentication]
    serializer_class=RegisterSerializer
    queryset=CustomUser.objects.all()
    permission_classes=[IsAuthenticated,RegisterPermission]


    def perform_create(self, serializer):


        if self.request.user.role =='admin':
            data=self.request.data.get('role')
            if not data:
                return serializer.save(role='employee')

        if self.request.user.role =='supervisor':
            data=self.request.data.get('role')
            if data:
                raise ValidationError('you cannot assign role')
            return serializer.save(role='employee')
        return serializer.save()



class PendingListView(ModelViewSet):

    authentication_classes=[TokenAuthentication]
    serializer_class=PendingSerializer
    permission_classes=[IsAuthenticated,PendingListPermission]

    def get_queryset(self):

        if self.request.user.role=='employee':
            return PendingList.objects.filter(employee=self.request.user)

        return PendingList.objects.filter(status='pending')

    def perform_create(self, serializer):
        return serializer.save(employee=self.request.user)
    def perform_update(self, serializer):
        return serializer.save(status='pending')



class DecidingApiView(CreateAPIView):

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated,DecisionPermission]
    def get_queryset(self):
        return PendingList.objects.filter(status='pending')

    def create(self, request, *args, **kwargs):

        decision = self.kwargs.get('decision')
        if decision not in ['accept','reject']:
            return Response(status=status.HTTP_400_BAD_REQUEST)
        data = get_object_or_404(self.get_queryset(),id=kwargs.get('pk'))
        if decision == "accept":

            profile = Profile.objects.filter(owner=data.employee).first()

            if not profile:
                return Response(
                    {"error": "Employee profile does not exist.Inform to create profile"},
                    status=status.HTTP_400_BAD_REQUEST
                    )
            
            if (profile.wage <= 0 or
                profile.over_time_wage <= 0 or
                profile.working_time <= 0):
                    return Response(
                        {
                            "error": "Cannot accept attendance. Please configure employee wage, overtime wage and working time."
                        },
                        status=status.HTTP_400_BAD_REQUEST)  
                      
            accepted_data={

                "start_date":data.start_date,
                "start_time":data.start_time,
                "stop_date":data.stop_date,
                "stop_time":data.stop_time,
                "owner": Profile.objects.get(owner=data.employee).id,
                "break_time":data.break_time
            
            }
            print(accepted_data)
            ser=MainTableSerializer(data=accepted_data)
            if ser.is_valid():
                ser.save()
                data.delete()
                return Response({"status": "added to main table"})
            return Response(ser.errors,status=status.HTTP_400_BAD_REQUEST)
        else :
            data.status='rejected'
            data.save()
            return Response(
                {"message": "Request rejected"},
                status=status.HTTP_200_OK
            )



class ProfileViewSet(ModelViewSet):

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated,ProfilePermissions]

    def get_serializer_class(self):

        if self.request.user.role in ['admin','supervisor']:
            return SupervisorProfileSerializer

        return EmployeeProfileSerializer

    def get_queryset(self):

        if self.request.user.role in ['admin','supervisor']:
            return Profile.objects.filter(owner__role="employee")
        return Profile.objects.filter(owner=self.request.user)


    def perform_create(self, serializer):

        if Profile.objects.filter(owner=self.request.user).exists():
            raise serializers.ValidationError("Profile already exists")
        return serializer.save(owner=self.request.user)



class MainTableViewSet(ReadOnlyModelViewSet):

    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    serializer_class = MainTableSerializer

    def get_queryset(self):

        user = self.request.user

        if user.role in ['admin', 'supervisor']:
            return MainTable.objects.select_related('owner__owner').all()

        elif user.role == 'employee':
            return MainTable.objects.filter(
                owner__owner=user
            ).select_related('owner__owner')

        return MainTable.objects.none()

    def list(self, request, *args, **kwargs):

        queryset = self.get_queryset()

        serializer = self.get_serializer(queryset, many=True)

        if request.user.role in ['admin', 'supervisor']:

            totals = queryset.values(
                'owner__owner__id',
                'owner__owner__username'
            ).annotate(
                total_amount=Sum('amount')
            )

            return Response({
                'employee_totals': list(totals),
                'records': serializer.data
            })

        total = queryset.aggregate(
            total_amount=Sum('amount')
        )['total_amount'] or 0

        return Response({
            'total_amount': total,
            'records': serializer.data
        })