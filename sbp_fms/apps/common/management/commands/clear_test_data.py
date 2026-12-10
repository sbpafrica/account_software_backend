from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.organizations.context import clear_current_organization


# Ordered from leaf/dependent models to root models so PROTECT constraints never fail.
DELETION_ORDER = [
    # Django built-in transient/log tables
    ('admin', 'LogEntry'),
    ('sessions', 'Session'),

    # Common operational/audit tables
    ('common', 'AuditLog'),
    ('common', 'DocumentAttachment'),
    ('common', 'IdempotencyRecord'),
    ('common', 'ImportJob'),
    ('common', 'ImportTemplate'),

    # Contracts & Budgeting
    ('contracts', 'Contract'),
    ('budgeting', 'BudgetLine'),
    ('budgeting', 'Budget'),

    # Fixed Assets
    ('assets', 'DepreciationScheduleLine'),
    ('assets', 'DepreciationRun'),
    ('assets', 'FixedAsset'),
    ('assets', 'AssetCategory'),

    # Invoicing
    ('invoicing', 'InvoiceDeliveryLog'),
    ('invoicing', 'InvoiceTaxLine'),
    ('invoicing', 'InvoiceLine'),
    ('invoicing', 'Invoice'),
    ('invoicing', 'RecurringSchedule'),
    ('invoicing', 'BillableItem'),
    ('invoicing', 'InvoiceTemplate'),
    ('invoicing', 'InvoiceCategory'),

    # Receivables
    ('receivables', 'ReceiptAllocation'),
    ('receivables', 'PaymentReceipt'),
    ('receivables', 'ClientInvoiceLine'),
    ('receivables', 'ClientInvoice'),
    ('receivables', 'ClientInvoiceTemplate'),
    ('receivables', 'Client'),

    # Payables
    ('payables', 'ExpenseClaimLine'),
    ('payables', 'ExpenseClaim'),
    ('payables', 'VoucherLine'),
    ('payables', 'PaymentVoucher'),
    ('payables', 'InvoiceLine'),
    ('payables', 'SupplierInvoice'),
    ('payables', 'GRNLine'),
    ('payables', 'GoodsReceivedNote'),
    ('payables', 'POLine'),
    ('payables', 'PurchaseOrder'),
    ('payables', 'Supplier'),

    # Payroll Escrow
    ('payroll_escrow', 'PayrollBatch'),

    # Treasury
    ('treasury', 'BankReconciliation'),
    ('treasury', 'BankStatementLine'),
    ('treasury', 'BankStatement'),
    ('treasury', 'BankTransaction'),
    ('treasury', 'BankFeedConnection'),
    ('treasury', 'BankAccount'),

    # Taxation & Consolidation
    ('taxation', 'TaxRule'),
    ('consolidation', 'FXRevaluationRun'),
    ('consolidation', 'ExchangeRate'),

    # General Ledger
    ('ledger', 'JournalLine'),
    ('ledger', 'JournalEntry'),
    ('ledger', 'Account'),
    ('ledger', 'CostCentre'),
    ('ledger', 'Department'),
    ('ledger', 'CompanyProfile'),

    # Organizations & Billing
    ('organizations', 'PaymentWebhookLog'),
    ('organizations', 'SubscriptionTransaction'),
    ('organizations', 'OrganizationInvitation'),
    ('organizations', 'OrganizationMembership'),
    ('organizations', 'Organization'),

    # Users (deleted last after all PROTECT references are cleared)
    ('users', 'User'),
]


class Command(BaseCommand):
    help = (
        "Clears all test/tenant/user data from the database while preserving "
        "RBAC Permissions, System Roles, and (by default) Subscription Plans."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Required to actually delete data from the database.',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show record counts that would be deleted without modifying the database.',
        )
        parser.add_argument(
            '--drop-plans',
            action='store_true',
            help='Also delete SubscriptionPlan records (preserved by default).',
        )

    def handle(self, *args, **options):
        confirm = options['confirm']
        dry_run = options['dry_run']
        drop_plans = options['drop_plans']

        if not confirm and not dry_run:
            raise CommandError(
                "Refusing to wipe database without --confirm. "
                "Run with --dry-run first to inspect record counts, then pass --confirm."
            )

        targets = list(DELETION_ORDER)
        if drop_plans:
            # Insert before users.User (or anywhere after SubscriptionTransaction)
            targets.insert(-1, ('organizations', 'SubscriptionPlan'))

        clear_current_organization()

        if dry_run:
            self.stdout.write(self.style.WARNING("[DRY RUN] No records will be deleted."))
            total = 0
            for app_label, model_name in targets:
                model = apps.get_model(app_label, model_name)
                count = model.objects.all().count()
                if count:
                    self.stdout.write(f"  - {app_label}.{model_name}: {count}")
                    total += count
            self.stdout.write(self.style.SUCCESS(f"Total records that would be deleted: {total}"))
            self._print_preserved(drop_plans)
            return

        total_deleted = 0
        with transaction.atomic():
            for app_label, model_name in targets:
                model = apps.get_model(app_label, model_name)
                count, _ = model.objects.all().delete()
                if count:
                    self.stdout.write(f"  - Deleted {count} {app_label}.{model_name} record(s)")
                    total_deleted += count

        self.stdout.write(self.style.SUCCESS(f"Database cleared successfully ({total_deleted} total object(s) removed)."))
        self._print_preserved(drop_plans)
        self.stdout.write(self.style.MIGRATE_HEADING("Next step: create your admin user with `python manage.py createsuperuser`"))

    def _print_preserved(self, drop_plans: bool):
        perm_count = apps.get_model('users', 'Permission').objects.count()
        role_count = apps.get_model('users', 'Role').objects.count()
        plan_count = apps.get_model('organizations', 'SubscriptionPlan').objects.count()
        self.stdout.write(
            f"Preserved system data: users.Permission={perm_count}, users.Role={role_count}"
            + ("" if drop_plans else f", organizations.SubscriptionPlan={plan_count}")
        )
