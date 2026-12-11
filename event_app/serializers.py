from rest_framework import serializers
from .models import *
from .calculating_functions import *
from django.contrib.auth.password_validation import validate_password
import re
from datetime import datetime
from decimal import Decimal


class RegisterSerializer(serializers.ModelSerializer):

    class Meta:
        model=CustomUser
        fields=['username','password','email','phone','role']

    password=serializers.CharField(write_only=True)

    def validate_password(self, value):

        user = CustomUser(
        username=self.initial_data.get('username'),
        email=self.initial_data.get('email')
        )

        validate_password(value, user=user)

        return value


    def validate_username(self, value):
        if len(value) < 5:
            raise serializers.ValidationError(
                "Username must contain at least 5 characters."
            )

        if not re.fullmatch(r'[a-zA-Z_][a-zA-Z0-9_]*', value):
            raise serializers.ValidationError(
                "Username must start with a letter or underscore and contain only letters, numbers, and underscores."
            )

        return value

    def validate_phone(self, value):

        pattern = r'^(?:[6-9]\d{9}|\+91[6-9]\d{9})$'

        if not re.fullmatch(pattern, value):
            raise serializers.ValidationError(
                "Enter a valid Indian mobile number (10 digits or +91 followed by 10 digits)."
            )

        return value


    def create(self, validated_data):
        return CustomUser.objects.create_user(**validated_data)

    

class PendingSerializer(serializers.ModelSerializer):

    employee=serializers.StringRelatedField(read_only=True)

    class Meta:
        model=PendingList
        fields='__all__'
        read_only_fields=['employee',"status"]

    def validate(self, attrs):

        start_date = attrs.get('start_date')
        start_time = attrs.get('start_time')

        stop_date = attrs.get('stop_date')
        stop_time = attrs.get('stop_time')

        start = datetime.combine(start_date, start_time)
        stop = datetime.combine(stop_date, stop_time)


        if stop <= start:
            raise serializers.ValidationError(
                "Stop date and time must be after start date and time."
            )


        break_time = attrs.get('break_time')

        total_duration = (
            Decimal(str((stop - start).total_seconds()))
            / Decimal('3600')
        )


        if break_time < Decimal('0'):
            raise serializers.ValidationError({
                'break_time': 'Break time cannot be negative.'
            })

        if break_time > Decimal('5'):
            raise serializers.ValidationError({
                'break_time': 'Break time cannot exceed 5 hours.'
            })

        if break_time >= total_duration:
            raise serializers.ValidationError({
                'break_time': 'Break time must be less than total attendance duration.'
            })

    
        request = self.context.get('request')
        employee = request.user


        pending_records = PendingList.objects.filter(
            employee=employee
        )


        approved_records = MainTable.objects.filter(
            owner__owner=employee
        )

        for record in pending_records:

            old_start = datetime.combine(
                record.start_date, record.start_time
            )

            old_stop = datetime.combine(
                record.stop_date, record.stop_time
            )

            if start < old_stop and stop > old_start:
                raise serializers.ValidationError(
                    "Attendance overlaps with an existing pending record."
                )

    
        for record in approved_records:

            old_start = datetime.combine(
                record.start_date, record.start_time
            )

            old_stop = datetime.combine(
                record.stop_date, record.stop_time
            )

            if start < old_stop and stop > old_start:
                raise serializers.ValidationError(
                    "Attendance overlaps with an existing approved record."
                )

        return attrs


class EmployeeProfileSerializer(serializers.ModelSerializer):

    name=serializers.SerializerMethodField()

    class Meta:
            model=Profile
            fields='__all__'
            read_only_fields=['wage','over_time_wage','id','owner','working_time']

    def get_name(self,obj):
         return obj.owner.username

    

class SupervisorProfileSerializer(serializers.ModelSerializer):

    name=serializers.SerializerMethodField()

    class Meta:
            model=Profile
            fields='__all__'
            read_only_fields=['photo','age','id','owner']

    def get_name(self,obj):
             return obj.owner.username

class MainTableSerializer(serializers.ModelSerializer):

    break_time = serializers.DecimalField(max_digits=5,decimal_places=2,write_only=True,required=False,default=0)

    class Meta:
        model = MainTable
        fields = '__all__'

        read_only_fields = ['duration','working_time','over_time','amount']

    def create(self, validated_data):

        start_date = validated_data.get('start_date')
        start_time = validated_data.get('start_time')
        stop_date = validated_data.get('stop_date')
        stop_time = validated_data.get('stop_time')
        break_time = validated_data.get('break_time')

        profile = validated_data.get('owner')

        duration, working_time, over_time, amount = calculate_attendance(
            start_date,
            start_time,
            stop_date,
            stop_time,
            break_time,
            profile
        )

        return MainTable.objects.create(
            start_date=start_date,
            start_time=start_time,
            stop_date=stop_date,
            stop_time=stop_time,
            duration=duration,
            working_time=working_time,
            over_time=over_time,
            amount=amount,
            owner=profile
        )