
# --- Data Model ---
class Company:
    def __init__(self, name, area, street_name, owner_name=None, charging_coefficient=1.0, page=0, billing_period_months=2):
        self.name = name
        self.area = float(area)
        self.street_name = street_name
        self.owner_name = owner_name
        self.charging_coefficient = float(charging_coefficient)
        self.page = int(page)
        self.billing_period_months = int(billing_period_months)
        self.bills = []

    def to_dict(self):
        return {
            'name': self.name,
            'area': self.area,
            'street_name': self.street_name,
            'owner_name': self.owner_name,
            'charging_coefficient': self.charging_coefficient,
            'page': self.page,
            'billing_period_months': self.billing_period_months,
            'bills': self.bills,
        }

    @classmethod
    def from_dict(cls, data):
        """Creates a Company object from a dictionary."""
        # Handle older data without street_name
        street_name = data.get('street_name', '')
        owner_name = data.get('owner_name', '')  
        charging_coefficient = data.get('charging_coefficient', 1.0)
        page = data.get('page', 0)
        billing_period_months = data.get('billing_period_months', 2)
        company = cls(data['name'], data['area'], street_name, owner_name, charging_coefficient, page, billing_period_months)
        # Handle conversion for old data format if needed
        for bill in data['bills']:
            if 'base_bill_amount' not in bill:
                bill['base_bill_amount'] = bill.get('amount', 0)
                bill['penalty_amount'] = 0.0
                bill['previous_dept'] = 0.0  # Add default for previous debt
                bill['total_bill_amount'] = bill['base_bill_amount']
                bill['paid_amount'] = bill['total_bill_amount'] if bill.get('paid', False) else 0.0
                bill['is_paid_in_full'] = bill.get('paid', False)
                if 'amount' in bill:
                    del bill['amount']
                if 'paid' in bill:
                    del bill['paid']
                if 'penalty_applied' in bill:
                    del bill['penalty_applied']
        company.bills = data['bills']
        return company

    def get_current_bill(self):
        """Returns the most recent bill, which is the 'active' one."""
        if not self.bills:
            return None
        # Sort bills by month to find the latest one
        return sorted(self.bills, key=lambda x: x['month'], reverse=True)[0]

    def issue_monthly_bill(self, current_persian_period, cost_per_unit_area, profit):
        """
        Issues a new cumulative bill for the current Persian month.
        The new bill includes the base amount, the previous month's unpaid balance,
        and a penalty on that unpaid balance.
        Only one bill is considered 'active' at a time.
        """
        current_bill = self.get_current_bill()

        if current_bill and current_bill['month'] == current_persian_period:
            return False, f"صورتحساب برای {current_persian_period} از قبل برای {self.name} وجود دارد."

        base_bill = self.area * cost_per_unit_area * self.charging_coefficient * self.billing_period_months
        penalty = 0.0
        previous_unpaid_balance = 0.0

        if current_bill and not current_bill['is_paid_in_full']:
            previous_unpaid_balance = current_bill['total_bill_amount'] - current_bill['paid_amount']
            penalty = previous_unpaid_balance * profit * self.billing_period_months

        total_bill = base_bill + previous_unpaid_balance + penalty

        self.bills.append({
            'month': current_persian_period,
            'base_bill_amount': base_bill,
            'penalty_amount': penalty,
            'previous_dept': previous_unpaid_balance,  # Add the new field
            'total_bill_amount': total_bill,
            'paid_amount': 0.0,
            'is_paid_in_full': False
        })
        return True, f"صورتحساب تجمعی جدید برای {current_persian_period} برای {self.name} صادر شد: {total_bill:.2f}"

    def make_payment(self, payment_amount):
        """
        Applies a payment to the single active bill.
        Returns the remaining balance on that bill.
        """
        current_bill = self.get_current_bill()
        if not current_bill:
            return None

        current_bill['paid_amount'] += payment_amount
        remaining_balance = current_bill['total_bill_amount'] - current_bill['paid_amount']
        if remaining_balance <= 0.01:
            current_bill['paid_amount'] = current_bill['total_bill_amount']
            current_bill['is_paid_in_full'] = True
            return 0.0
        return remaining_balance
