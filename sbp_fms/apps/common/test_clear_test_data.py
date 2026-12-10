import pytest
from io import StringIO
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.users.models import User, Role, Permission
from apps.organizations.models import Organization, SubscriptionPlan
from apps.ledger.models import Account, JournalEntry
from apps.receivables.models import Client, ClientInvoice
from apps.payables.models import Supplier


@pytest.mark.django_db
class TestClearTestDataCommand:
    def test_requires_confirm_or_dry_run(self):
        with pytest.raises(CommandError, match='--confirm'):
            call_command('clear_test_data')

    def test_dry_run_and_confirm_after_seed(self):
        # Seed full demo dataset across all modules
        call_command('seed_database', stdout=StringIO())

        assert User.objects.count() > 0
        assert Organization.objects.count() > 0
        assert Account.objects.count() > 0
        assert JournalEntry.objects.count() > 0
        assert Client.objects.count() > 0
        assert Supplier.objects.count() > 0
        assert Permission.objects.count() > 0
        assert Role.objects.count() > 0
        assert SubscriptionPlan.objects.count() > 0

        perm_count = Permission.objects.count()
        role_count = Role.objects.count()
        plan_count = SubscriptionPlan.objects.count()

        # Dry run must leave all records intact
        dry_out = StringIO()
        call_command('clear_test_data', '--dry-run', stdout=dry_out)
        assert '[DRY RUN]' in dry_out.getvalue()
        assert User.objects.count() > 0
        assert Organization.objects.count() > 0

        # Confirm run must wipe all tenant/user/transactional data while preserving roles/perms/plans
        out = StringIO()
        call_command('clear_test_data', '--confirm', stdout=out)
        output = out.getvalue()
        assert 'Database cleared successfully' in output

        assert User.objects.count() == 0
        assert Organization.objects.count() == 0
        assert Account.objects.count() == 0
        assert JournalEntry.objects.count() == 0
        assert Client.objects.count() == 0
        assert ClientInvoice.objects.count() == 0
        assert Supplier.objects.count() == 0

        assert Permission.objects.count() == perm_count
        assert Role.objects.count() == role_count
        assert SubscriptionPlan.objects.count() == plan_count
