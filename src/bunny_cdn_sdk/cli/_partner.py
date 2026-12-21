"""Partner Portal CLI sub-app."""

from __future__ import annotations

import sys
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Any

from cyclopts import App, Parameter

from bunny_cdn_sdk import partner
from bunny_cdn_sdk.cli._options import WHEN_FORMATS, UsageError, examples, when
from bunny_cdn_sdk.cli._output import (
    Injected,
    api_client,
    echo,
    err_console,
    output_result,
    sdk_errors,
)

if TYPE_CHECKING:
    from collections.abc import Callable

partner_app = App(
    name="partner",
    help="Partner Portal: customers, billing, pricing. Uses --partner-api-key.",
)
customer_app = App(name="customer", help="Partner customers.")
product_app = App(name="product", help="Per-customer product access.")
partner_app.command(customer_app)
customer_app.command(product_app)

_CUSTOMER_COLS = ["CustomerUserId", "Email", "CompanyName", "ContractBillingType", "ContractValue"]
_BILLING_COLS = ["Id", "Amount", "Type", "Timestamp", "InvoiceAvailable"]
_PRODUCT_COLS = ["ProductId", "IsEnabled", "ResourceCount"]
_AUDIT_COLS = ["Timestamp", "Product", "ResourceType", "ResourceId", "Action", "ActorId"]


class _Order(StrEnum):
    Ascending = "Ascending"
    Descending = "Descending"


# Spec's PartnerCustomerProductType, lowercased and without separators.
_PRODUCTS = {
    "cdn": 1,
    "database": 2,
    "bunnydb": 2,
    "dns": 3,
    "magiccontainers": 4,
    "optimizer": 5,
    "scripting": 6,
    "edgescripting": 6,
    "shield": 7,
    "storage": 8,
    "stream": 9,
}


_PRODUCT_HELP = (
    "Product name (cdn, database, dns, magic-containers, optimizer, scripting, shield, "
    "storage, stream; case and -/_ ignored) or number 1-9"
)


def _product_id(value: str) -> int:
    key = value.lower().replace("-", "").replace("_", "")
    pid = _PRODUCTS.get(key) or (int(key) if key.isdecimal() else 0)
    if pid not in _PRODUCTS.values():
        msg = f"unknown product '{value}' (use 1-9 or cdn, database, dns, magic-containers, ...)"
        raise UsageError(msg, "PRODUCT")
    return pid


def _run(
    state: Injected,
    call: Callable[[partner.PartnerClient], Any],
    columns: list[str] | None = None,
    *,
    sort_keys: bool = True,
) -> None:
    """Run ``call(client)`` and print the result (JSON when no columns or a JSON output format)."""
    client = api_client(state, partner.PartnerClient, partner=True)
    with sdk_errors():
        output_result(
            call(client),
            columns=columns,
            json_mode=state.json_output or columns is None,
            sort_keys=sort_keys,
        )


@partner_app.command(name="overview")
def overview(*, state: Injected) -> None:
    """Show the partner overview."""
    _run(state, lambda c: c.get_partner_overview(), sort_keys=False)


@partner_app.command(name="contract")
def contract(*, state: Injected) -> None:
    """Show the partner contract."""
    _run(state, lambda c: c.get_contract())


@partner_app.command(name="pricing")
def pricing(*, state: Injected) -> None:
    """Show the partner pricing."""
    _run(state, lambda c: c.get_partner_pricing())


@customer_app.command(name="list")
def customer_list(*, state: Injected) -> None:
    """List customers."""
    _run(state, lambda c: c.list_customers(), _CUSTOMER_COLS)


@customer_app.command(name="get")
def customer_get(
    id: Annotated[str, Parameter(help="Customer user ID")], /, *, state: Injected
) -> None:
    """Show a customer overview."""
    _run(state, lambda c: c.get_customer_overview(id), sort_keys=False)


@customer_app.command(
    name="create",
    help_epilogue=examples(
        "bunnycdn partner customer create jane@example.com",
        "bunnycdn partner customer create jane@example.com \\",
        "  --first-name Jane --last-name Doe --country US \\",
        "  --company-name 'Example Inc'",
    ),
)
def customer_create(
    email: Annotated[str, Parameter(help="Email address of the new customer account")],
    /,
    *,
    first_name: Annotated[str | None, Parameter(help="Customer's first name")] = None,
    last_name: Annotated[str | None, Parameter(help="Customer's last name")] = None,
    country: Annotated[
        str | None, Parameter(help="Two-letter ISO country code, e.g. US, DE")
    ] = None,
    billing_email: Annotated[
        str | None, Parameter(help="Email for invoices, if different from the account email")
    ] = None,
    company_name: Annotated[str | None, Parameter(help="Company name, e.g. 'Example Inc'")] = None,
    company_vat_number: Annotated[
        str | None, Parameter(help="Company VAT number, e.g. DE123456789")
    ] = None,
    internal_notes: Annotated[
        str | None, Parameter(help="Free-text note, visible to partners only")
    ] = None,
    state: Injected,
) -> None:
    """Create a customer account."""
    fields = {
        "FirstName": first_name,
        "LastName": last_name,
        "Country": country,
        "BillingEmail": billing_email,
        "CompanyName": company_name,
        "CompanyVatNumber": company_vat_number,
        "InternalNotes": internal_notes,
    }
    _run(state, lambda c: c.create_customer(email, **{k: v for k, v in fields.items() if v}))


@customer_app.command(name="invite")
def customer_invite(
    email: Annotated[str, Parameter(help="Email address to invite")], /, *, state: Injected
) -> None:
    """Invite a user to become a customer."""
    _run(state, lambda c: c.invite_customer(email))


@customer_app.command(name="billing")
def customer_billing(
    id: Annotated[str, Parameter(help="Customer user ID")], /, *, state: Injected
) -> None:
    """List a customer's billing records."""
    client = api_client(state, partner.PartnerClient, partner=True)
    with sdk_errors():
        data = client.get_customer_billing(id)
        if state.json_output:
            output_result(data, json_mode=True, sort_keys=False)
        else:
            output_result(data.get("BillingRecords") or [], columns=_BILLING_COLS)


@customer_app.command(
    name="invoice",
    help_epilogue=examples(
        "bunnycdn partner customer invoice 4a1b2c 12345",
        "bunnycdn partner customer invoice 4a1b2c 12345 -o inv.pdf",
        "bunnycdn partner customer invoice 4a1b2c 12345 -o - > inv.pdf",
    ),
)
def customer_invoice(
    id: Annotated[str, Parameter(help="Customer user ID")],
    billing_record_id: Annotated[
        int, Parameter(help="Billing record ID (the Id column of `customer billing`)")
    ],
    /,
    *,
    output: Annotated[
        str | None,
        Parameter(
            name=("--output", "-o"),
            allow_leading_hyphen=True,  # "-o -" means stdout
            help="File to write (default: invoice-<ID>.pdf); '-' writes the PDF to stdout",
        ),
    ] = None,
    state: Injected,
) -> None:
    """Download an invoice PDF."""
    client = api_client(state, partner.PartnerClient, partner=True)
    with sdk_errors():
        pdf = client.download_invoice_pdf(id, billing_record_id)
        path = output or f"invoice-{billing_record_id}.pdf"
        if path == "-":
            sys.stdout.buffer.write(pdf)
            sys.stdout.buffer.flush()
        else:
            Path(path).write_bytes(pdf)
        err_console.print(
            f"Wrote invoice {billing_record_id} to {'stdout' if path == '-' else path}."
        )


@customer_app.command(name="pricing")
def customer_pricing(
    id: Annotated[str, Parameter(help="Customer user ID")], /, *, state: Injected
) -> None:
    """Show a customer's pricing."""
    _run(state, lambda c: c.get_customer_pricing(id))


@customer_app.command(
    name="audit",
    help_epilogue=examples(
        "bunnycdn partner customer audit 4a1b2c",
        "bunnycdn partner customer audit 4a1b2c yesterday --all",
        "bunnycdn partner customer audit 4a1b2c 2026-10-15 \\",
        "  --resource-id 12345 --order Descending --limit 50",
    ),
)
def customer_audit(
    id: Annotated[str, Parameter(help="Customer user ID")],
    date: Annotated[str, Parameter(help=f"Day to show: {WHEN_FORMATS}")] = "today",
    /,
    *,
    product: Annotated[
        tuple[str, ...],
        Parameter(
            help="Only this product, as shown in the Product column (repeatable)",
            show_default=False,
        ),
    ] = (),
    resource_type: Annotated[
        tuple[str, ...],
        Parameter(
            help="Only this resource type, as shown in the ResourceType column (repeatable)",
            show_default=False,
        ),
    ] = (),
    resource_id: Annotated[
        tuple[str, ...],
        Parameter(
            help="Only this resource ID, e.g. a pull zone ID (repeatable)", show_default=False
        ),
    ] = (),
    actor_id: Annotated[
        tuple[str, ...],
        Parameter(help="Only actions by this user ID (repeatable)", show_default=False),
    ] = (),
    order: Annotated[
        _Order | None, Parameter(help="Sort by time; the API default applies if omitted")
    ] = None,
    limit: Annotated[
        int | None, Parameter(help="Maximum entries per page (default: the API's page size)")
    ] = None,
    all_: Annotated[bool, Parameter(help="Follow continuation tokens through all pages")] = False,
    state: Injected,
) -> None:
    """Show a customer's audit log (one page, or every page with --all).

    Shows one day. Repeat a filter to match any of several values;
    different filters combine.
    """
    client = api_client(state, partner.PartnerClient, partner=True)
    date = when(date, hint="DATE").date().isoformat()
    filters: dict[str, Any] = {
        "product": list(product) or None,
        "resource_type": list(resource_type) or None,
        "resource_id": list(resource_id) or None,
        "actor_id": list(actor_id) or None,
        "order": order.value if order else None,
        "limit": limit,
    }
    with sdk_errors():
        if all_:
            rows = list(client.iter_audit_log(id, date, **filters))
        else:
            page = client.get_audit_log(id, date, **filters)
            if state.json_output:
                output_result(page, json_mode=True, sort_keys=False)
                return
            rows = page.get("Logs") or []
            if page.get("HasMoreData"):
                err_console.print("More entries available; use --all.")
        output_result(rows, columns=_AUDIT_COLS, json_mode=state.json_output, sort_keys=False)


@product_app.command(name="list")
def product_list(
    id: Annotated[str, Parameter(help="Customer user ID")], /, *, state: Injected
) -> None:
    """List a customer's products and whether each is enabled."""
    _run(state, lambda c: c.list_customer_products(id), _PRODUCT_COLS)


def _set_product(state: Injected, id: str, product: str, *, enabled: bool) -> None:
    pid = _product_id(product)
    client = api_client(state, partner.PartnerClient, partner=True)
    with sdk_errors():
        client.set_customer_product(id, pid, enabled=enabled)
        echo(f"{'Enabled' if enabled else 'Disabled'} product {pid} for {id}.")


@product_app.command(
    name="enable",
    help_epilogue=examples(
        "bunnycdn partner customer product enable 4a1b2c cdn",
        "bunnycdn partner customer product enable 4a1b2c magic-containers",
        "bunnycdn partner customer product enable 4a1b2c 8",
    ),
)
def product_enable(
    id: Annotated[str, Parameter(help="Customer user ID")],
    product: Annotated[str, Parameter(help=_PRODUCT_HELP)],
    /,
    *,
    state: Injected,
) -> None:
    """Enable a product for a customer."""
    _set_product(state, id, product, enabled=True)


@product_app.command(
    name="disable",
    help_epilogue=examples(
        "bunnycdn partner customer product disable 4a1b2c dns",
        "bunnycdn partner customer product disable 4a1b2c 3",
    ),
)
def product_disable(
    id: Annotated[str, Parameter(help="Customer user ID")],
    product: Annotated[str, Parameter(help=_PRODUCT_HELP)],
    /,
    *,
    state: Injected,
) -> None:
    """Disable a product for a customer."""
    _set_product(state, id, product, enabled=False)
