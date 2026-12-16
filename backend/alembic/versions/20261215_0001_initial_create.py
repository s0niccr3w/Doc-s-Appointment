"""Initial schema: Users, AppointmentRequests, DoctorAvailability, Appointments, Notifications.

Revision ID: 0001
Revises: 
Create Date: 2026-12-15 11:54:10.677733

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0001'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('Users',
    sa.Column('Id', sa.Integer(), nullable=False),
    sa.Column('Email', sa.String(length=100), nullable=False),
    sa.Column('PasswordHash', sa.String(length=255), nullable=False),
    sa.Column('Role', sa.String(length=20), nullable=False),
    sa.Column('Name', sa.String(length=100), nullable=False),
    sa.Column('CreatedAt', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('Id', name=op.f('PK_Users'))
    )
    with op.batch_alter_table('Users', schema=None) as batch_op:
        batch_op.create_index('IX_Users_Email', ['Email'], unique=True)

    op.create_table('AppointmentRequests',
    sa.Column('Id', sa.Integer(), nullable=False),
    sa.Column('PatientId', sa.Integer(), nullable=False),
    sa.Column('RequestDate', sa.DateTime(), nullable=False),
    sa.Column('StartTime', sa.Time(), nullable=False),
    sa.Column('EndTime', sa.Time(), nullable=False),
    sa.Column('Status', sa.Integer(), nullable=False),
    sa.Column('CreatedAt', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['PatientId'], ['Users.Id'], name=op.f('FK_AppointmentRequests_Users_PatientId')),
    sa.PrimaryKeyConstraint('Id', name=op.f('PK_AppointmentRequests'))
    )
    with op.batch_alter_table('AppointmentRequests', schema=None) as batch_op:
        batch_op.create_index('IX_AppointmentRequests_PatientId', ['PatientId'], unique=False)
        batch_op.create_index('IX_AppointmentRequests_Status', ['Status'], unique=False)

    op.create_table('DoctorAvailability',
    sa.Column('Id', sa.Integer(), nullable=False),
    sa.Column('DoctorId', sa.Integer(), nullable=False),
    sa.Column('AvailableDate', sa.DateTime(), nullable=False),
    sa.Column('StartTime', sa.Time(), nullable=False),
    sa.Column('EndTime', sa.Time(), nullable=False),
    sa.Column('CreatedAt', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['DoctorId'], ['Users.Id'], name=op.f('FK_DoctorAvailability_Users_DoctorId')),
    sa.PrimaryKeyConstraint('Id', name=op.f('PK_DoctorAvailability'))
    )
    with op.batch_alter_table('DoctorAvailability', schema=None) as batch_op:
        batch_op.create_index('IX_DoctorAvailability_AvailableDate', ['AvailableDate'], unique=False)
        batch_op.create_index('IX_DoctorAvailability_DoctorId', ['DoctorId'], unique=False)

    op.create_table('Appointments',
    sa.Column('Id', sa.Integer(), nullable=False),
    sa.Column('RequestId', sa.Integer(), nullable=False),
    sa.Column('PatientId', sa.Integer(), nullable=False),
    sa.Column('DoctorId', sa.Integer(), nullable=False),
    sa.Column('AppointmentDate', sa.DateTime(), nullable=False),
    sa.Column('StartTime', sa.Time(), nullable=False),
    sa.Column('EndTime', sa.Time(), nullable=False),
    sa.Column('Status', sa.Integer(), nullable=False),
    sa.Column('CreatedAt', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['DoctorId'], ['Users.Id'], name=op.f('FK_Appointments_Users_DoctorId')),
    sa.ForeignKeyConstraint(['PatientId'], ['Users.Id'], name=op.f('FK_Appointments_Users_PatientId')),
    sa.ForeignKeyConstraint(['RequestId'], ['AppointmentRequests.Id'], name=op.f('FK_Appointments_AppointmentRequests_RequestId')),
    sa.PrimaryKeyConstraint('Id', name=op.f('PK_Appointments'))
    )
    with op.batch_alter_table('Appointments', schema=None) as batch_op:
        batch_op.create_index('IX_Appointments_DoctorId', ['DoctorId'], unique=False)
        batch_op.create_index('IX_Appointments_PatientId', ['PatientId'], unique=False)
        batch_op.create_index('IX_Appointments_RequestId', ['RequestId'], unique=False)

    op.create_table('Notifications',
    sa.Column('Id', sa.Integer(), nullable=False),
    sa.Column('UserId', sa.Integer(), nullable=False),
    sa.Column('Title', sa.Text(), nullable=False),
    sa.Column('Message', sa.Text(), nullable=False),
    sa.Column('DoctorName', sa.Text(), nullable=True),
    sa.Column('PatientName', sa.Text(), nullable=True),
    sa.Column('AppointmentDate', sa.DateTime(), nullable=False),
    sa.Column('AppointmentStartTime', sa.Time(), nullable=False),
    sa.Column('AppointmentEndTime', sa.Time(), nullable=False),
    sa.Column('RelatedAppointmentId', sa.Integer(), nullable=False),
    sa.Column('CreatedAt', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['RelatedAppointmentId'], ['Appointments.Id'], name=op.f('FK_Notifications_Appointments_RelatedAppointmentId'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['UserId'], ['Users.Id'], name=op.f('FK_Notifications_Users_UserId')),
    sa.PrimaryKeyConstraint('Id', name=op.f('PK_Notifications'))
    )
    with op.batch_alter_table('Notifications', schema=None) as batch_op:
        batch_op.create_index('IX_Notifications_CreatedAt', ['CreatedAt'], unique=False)
        batch_op.create_index('IX_Notifications_RelatedAppointmentId', ['RelatedAppointmentId'], unique=False)
        batch_op.create_index('IX_Notifications_UserId', ['UserId'], unique=False)



def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('Notifications', schema=None) as batch_op:
        batch_op.drop_index('IX_Notifications_UserId')
        batch_op.drop_index('IX_Notifications_RelatedAppointmentId')
        batch_op.drop_index('IX_Notifications_CreatedAt')

    op.drop_table('Notifications')
    with op.batch_alter_table('Appointments', schema=None) as batch_op:
        batch_op.drop_index('IX_Appointments_RequestId')
        batch_op.drop_index('IX_Appointments_PatientId')
        batch_op.drop_index('IX_Appointments_DoctorId')

    op.drop_table('Appointments')
    with op.batch_alter_table('DoctorAvailability', schema=None) as batch_op:
        batch_op.drop_index('IX_DoctorAvailability_DoctorId')
        batch_op.drop_index('IX_DoctorAvailability_AvailableDate')

    op.drop_table('DoctorAvailability')
    with op.batch_alter_table('AppointmentRequests', schema=None) as batch_op:
        batch_op.drop_index('IX_AppointmentRequests_Status')
        batch_op.drop_index('IX_AppointmentRequests_PatientId')

    op.drop_table('AppointmentRequests')
    with op.batch_alter_table('Users', schema=None) as batch_op:
        batch_op.drop_index('IX_Users_Email')

    op.drop_table('Users')
