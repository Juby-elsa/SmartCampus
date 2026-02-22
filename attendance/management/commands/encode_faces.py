"""
Django management command to encode faces for all students with photos
"""
from django.core.management.base import BaseCommand
from accounts.models import Student
from attendance.face_recognition import update_student_face_encoding


class Command(BaseCommand):
    help = 'Encode faces for all students who have photos but no face encoding'

    def add_arguments(self, parser):
        parser.add_argument(
            '--enrollment',
            type=str,
            help='Encode face for a specific student by enrollment number',
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Encode faces for all students with photos',
        )

    def handle(self, *args, **options):
        if options['enrollment']:
            try:
                student = Student.objects.get(enrollment_number=options['enrollment'])
                if student.photo:
                    self.stdout.write(f'Encoding face for {student.enrollment_number}...')
                    if update_student_face_encoding(student, image_path=student.photo.path):
                        self.stdout.write(
                            self.style.SUCCESS(f'Successfully encoded face for {student.enrollment_number}')
                        )
                    else:
                        self.stdout.write(
                            self.style.ERROR(f'Failed to encode face for {student.enrollment_number}')
                        )
                else:
                    self.stdout.write(
                        self.style.WARNING(f'No photo found for {student.enrollment_number}')
                    )
            except Student.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'Student with enrollment {options["enrollment"]} not found')
                )
        
        elif options['all']:
            students = Student.objects.filter(photo__isnull=False).exclude(photo='')
            total = students.count()
            self.stdout.write(f'Found {total} students with photos')
            
            success_count = 0
            fail_count = 0
            
            for student in students:
                self.stdout.write(f'Processing {student.enrollment_number}...')
                if update_student_face_encoding(student, image_path=student.photo.path):
                    success_count += 1
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ Encoded {student.enrollment_number}')
                    )
                else:
                    fail_count += 1
                    self.stdout.write(
                        self.style.ERROR(f'✗ Failed {student.enrollment_number}')
                    )
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'\nCompleted: {success_count} successful, {fail_count} failed out of {total}'
                )
            )
        
        else:
            self.stdout.write(
                self.style.WARNING('Please specify --enrollment or --all')
            )

