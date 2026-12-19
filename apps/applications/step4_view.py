"""
applications/step4_view.py — Public document upload step (Step 4 of the wizard).

Documents are stored temporarily in the session as metadata references
and physically in private storage. The actual ApplicationDocument records
are created when the application is finally submitted.
"""

import os
import uuid
from django.shortcuts import render, redirect
from django.contrib import messages

from apps.products.models import Product
from .forms import ALLOWED_DOC_EXTENSIONS, MAX_DOC_UPLOAD_BYTES

SESSION_KEY = "kc_application_data"
DOC_SESSION_KEY = "kc_wizard_docs"


def _get_session_data(request):
    return request.session.get(SESSION_KEY, {})


def apply_step4(request):
    session = _get_session_data(request)
    if not session.get("step3"):
        return redirect("applications:step3")

    product_id = session.get("step1", {}).get("product_id")
    product = Product.objects.filter(pk=product_id).select_related("category").first()
    required_docs = product.product_requirements.filter(requirement_type="document").order_by("display_order") if product else []

    # Retrieve already-uploaded docs from session
    uploads = request.session.get(DOC_SESSION_KEY, [])

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "remove_doc":
            idx = int(request.POST.get("doc_index", -1))
            if 0 <= idx < len(uploads):
                uploads.pop(idx)
                request.session[DOC_SESSION_KEY] = uploads
                request.session.modified = True
            return redirect("applications:step4")

        if action == "upload":
            upload = request.FILES.get("file")
            doc_type = request.POST.get("document_type", "").strip()
            errors = []

            if not upload:
                errors.append("Please select a file.")
            elif not doc_type:
                errors.append("Please select a document type.")
            else:
                ext = os.path.splitext(upload.name)[1].lower()
                if ext not in ALLOWED_DOC_EXTENSIONS:
                    errors.append(f"File type '{ext}' is not allowed. Upload PDF, JPG, or PNG.")
                elif upload.size > MAX_DOC_UPLOAD_BYTES:
                    errors.append("File exceeds the 5 MB limit.")
                else:
                    # Sniff magic bytes
                    head = upload.read(8)
                    upload.seek(0)
                    magic = {b"%PDF": ".pdf", b"\xff\xd8\xff": ".jpg", b"\x89PNG": ".png"}
                    if not any(head.startswith(sig) for sig in magic):
                        errors.append("File content does not match its extension.")

            if errors:
                for err in errors:
                    messages.error(request, err)
            else:
                # Save to private storage immediately
                from apps.core.storage import PrivateDocumentStorage
                storage = PrivateDocumentStorage()
                safe_name = f"wizard/{uuid.uuid4().hex}{ext}"
                saved_name = storage.save(safe_name, upload)

                uploads.append({
                    "document_type": doc_type,
                    "file_name": upload.name[:300],
                    "stored_path": saved_name,
                })
                request.session[DOC_SESSION_KEY] = uploads
                request.session.modified = True
                messages.success(request, f"'{doc_type}' uploaded.")

            return redirect("applications:step4")

    return render(request, "public/applications/step4.html", {
        "product": product,
        "required_docs": required_docs,
        "uploads": uploads,
        "step": 4,
        "total_steps": 6,
    })
