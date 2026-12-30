# Revenue model calculator reference

All defaults are fictional 30-day exercises in USD. Rates are percentages by transition. Capacity is measured in outcomes. A dash means unknown. For marketplace, the default fee is 12% of transaction value.

| Case | Stages | Rates | Reach | Limit | Goal | Unit value | Metric |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| saas | trials → activated_workspaces → paid_workspaces | 40% × 20% | 300 | 30 | 24 | 25 | new_monthly_recurring_revenue |
| ecommerce | product_visitors → checkout_starts → first_orders | 8% × 50% | 1200 | 48 | 60 | 45 | gross_order_value |
| agency | qualified_accounts → proposals → paid_projects | 25% × 20% | 100 | 3 | 4 | 750 | initial_deposits |
| cohort | registrations → attendees → paid_seats | 60% × 25% | 160 | 24 | 30 | 200 | tuition_collected |
| digital | landing_visitors → sample_downloads → paid_licenses | 20% × 10% | 2400 | — | 40 | 29 | gross_license_sales |
| marketplace | requests → matches → completed_transactions | 75% × 80% | 120 | 70 | 60 | 100 | platform_fees |
| consulting | referrals → discovery_calls → paid_engagements | 50% × 25% | 36 | 6 | 5 | 900 | first_fees |
| subscription | visitors → trial_boxes → new_subscriptions | 10% × 25% | 2200 | 45 | 50 | 35 | initial_billings |
| local | inquiries → estimates → paid_jobs | 60% × 50% | 50 | 20 | 18 | 80 | gross_job_sales |
| enterprise | named_accounts → proposals → signed_contracts | 20% × 25% | 60 | 3 | 3 | 25000 | annual_contract_value |
| app | installs → activated_users → first_purchases | 40% × 5% | 1800 | — | 40 | 8 | gross_in_app_sales |
| creator | readers → support_page_visits → paying_supporters | 5% × 20% | 1800 | — | 20 | 10 | monthly_support |
| affiliate | readers → outbound_clicks → approved_orders | 10% × 5% | 3500 | — | 15 | 12 | approved_commissions |
| community | prospects → orientations → new_members | 50% × 25% | 200 | 20 | 25 | 30 | new_dues |
| productized | visitors → qualified_briefs → paid_packages | 10% × 40% | 400 | 10 | 12 | 500 | package_sales |

## Interpret the result

Round the required middle count up from target divided by the second rate as a fraction. Round entry up from that middle count divided by the first rate. A shortfall in reach is independent of a shortfall in delivery. Expected outcomes equal reach × both conversion fractions, capped at known capacity. Fractional projections are expectations. The cash or revenue figure at target is hypothetical even when capacity is insufficient.

The low and high scenarios multiply the **second** rate by 0.8 and 1.2, capped at 100%. This is a sensitivity check rather than a probability interval. Amounts use the supplied currency label without conversion. For the marketplace, count fees as the platform's value and report gross transaction value separately. A recurring monthly metric, contract value, deposit and collected cash have different time bases. Do not sum them across models.

For a hybrid business create separate workspaces and attribute each transaction once. When stages differ from all presets, use the manual workflow and document your own events. Keep the automated calculator limited to compatible three-stage funnels.
