"""
Email service for PyNuxtBase.

Provides functions for sending transactional emails using Django's email backend.
Configured for Mailpit in development, SMTP in production.
"""

import logging
from typing import Any

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags

logger = logging.getLogger(__name__)


def send_email(
    to_email: str | list[str],
    subject: str,
    template_name: str,
    context: dict[str, Any] | None = None,
    from_email: str | None = None,
) -> bool:
    """
    Send an email using Django's email backend with HTML template.

    Args:
        to_email: Recipient email address or list of addresses
        subject: Email subject line
        template_name: Template path relative to templates/ directory
        context: Template context dictionary
        from_email: Sender email (defaults to DEFAULT_FROM_EMAIL)

    Returns:
        bool: True if email sent successfully, False otherwise

    Example:
        >>> send_email(
        ...     to_email='user@example.com',
        ...     subject='Password Reset',
        ...     template_name='emails/password_reset.html',
        ...     context={'reset_link': 'https://example.com/reset/token123'}
        ... )
        True
    """
    if context is None:
        context = {}

    if from_email is None:
        from_email = settings.DEFAULT_FROM_EMAIL

    # Ensure to_email is a list
    if isinstance(to_email, str):
        to_email = [to_email]

    try:
        # Render HTML email from template
        html_content = render_to_string(template_name, context)

        # Create plain text version by stripping HTML tags
        text_content = strip_tags(html_content)

        # Create email message with both HTML and plain text versions
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=from_email,
            to=to_email,
        )
        msg.attach_alternative(html_content, "text/html")

        # Send email
        msg.send(fail_silently=False)

        logger.info(f"Email sent successfully to {to_email}: {subject}")
        return True

    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {subject}. Error: {e}")
        return False


def send_password_reset_email(
    to_email: str,
    reset_link: str,
    user_name: str | None = None,
) -> bool:
    """
    Send password reset email with reset link.

    Args:
        to_email: Recipient email address
        reset_link: Full URL with reset token
        user_name: User's display name (optional)

    Returns:
        bool: True if email sent successfully, False otherwise
    """
    context = {
        'reset_link': reset_link,
        'user_name': user_name or 'User',
        'site_name': 'PyNuxtBase',
    }

    return send_email(
        to_email=to_email,
        subject='Password Reset Request',
        template_name='emails/password_reset.html',
        context=context,
    )


def send_email_verification_email(
    to_email: str,
    verification_link: str,
    user_name: str | None = None,
) -> bool:
    """
    Send email verification email with verification link.

    Args:
        to_email: Recipient email address
        verification_link: Full URL with verification token
        user_name: User's display name (optional)

    Returns:
        bool: True if email sent successfully, False otherwise
    """
    context = {
        'verification_link': verification_link,
        'user_name': user_name or 'User',
        'site_name': 'PyNuxtBase',
    }

    return send_email(
        to_email=to_email,
        subject='Verify Your Email Address',
        template_name='emails/email_verification.html',
        context=context,
    )
