import json
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from ..db.database import get_connection
from ..models.schemas import ProjectCreate, ProjectUpdate, ProjectResponse
from .security import sanitize_text

class ProjectService:
    def _row_to_response(self, row) -> ProjectResponse:
        return ProjectResponse(
            id=row["id"],
            name=row["name"],
            product_url=row["product_url"] or "",
            product_name=row["product_name"] or "",
            brand=row["brand"] or "",
            price=row["price"] or "",
            product_description=row["product_description"] or "",
            product_features=json.loads(row["product_features"]) if row["product_features"] else [],
            product_images=json.loads(row["product_images"]) if row["product_images"] else [],
            selected_image=row["selected_image"] or "",
            target_audience=row["target_audience"] or "",
            brand_tone=row["brand_tone"] or "Confident & modern",
            generated_copies=json.loads(row["generated_copies"]) if row["generated_copies"] else [],
            selected_copy_index=row["selected_copy_index"] or 0,
            selected_template_id=row["selected_template_id"] or "product_focus",
            selected_format=row["selected_format"] or "1080x1080",
            banner_id=row["banner_id"] or "",
            banner_url=row["banner_url"] or "",
            banner_base64=row["banner_base64"] or "",
            status=row["status"] or "Ready",
            downloads_count=row["downloads_count"] or 0,
            created_at=row["created_at"],
            updated_at=row["updated_at"]
        )

    def list_projects(
        self,
        query: Optional[str] = None,
        sort_by: Optional[str] = "newest",
        user_id: str = "default",
        status_filter: Optional[str] = None,
        template_filter: Optional[str] = None,
    ) -> List[ProjectResponse]:
        conn = get_connection()
        cursor = conn.cursor()

        sql = "SELECT * FROM projects WHERE user_id = ?"
        params = [user_id]
        if query and query.strip():
            q = f"%{query.strip().lower()}%"
            sql += " AND (LOWER(name) LIKE ? OR LOWER(product_name) LIKE ? OR LOWER(brand) LIKE ?)"
            params.extend([q, q, q])
        if status_filter and status_filter.strip() and status_filter.lower() != "all":
            sql += " AND LOWER(status) = ?"
            params.append(status_filter.strip().lower())
        if template_filter and template_filter.strip() and template_filter.lower() != "all":
            sql += " AND selected_template_id = ?"
            params.append(template_filter.strip())

        if sort_by == "newest":
            sql += " ORDER BY created_at DESC"
        elif sort_by == "last_modified":
            sql += " ORDER BY updated_at DESC"
        else:
            sql += " ORDER BY updated_at DESC"

        cursor.execute(sql, params)
        rows = cursor.fetchall()
        projects = [self._row_to_response(r) for r in rows]
        conn.close()
        return projects

    def get_project(self, project_id: str, user_id: Optional[str] = None) -> Optional[ProjectResponse]:
        conn = get_connection()
        cursor = conn.cursor()
        if user_id:
            cursor.execute("SELECT * FROM projects WHERE id = ? AND user_id = ?", (project_id, user_id))
        else:
            cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            return None
        return self._row_to_response(row)

    def create_project(self, data: ProjectCreate, user_id: str = "default") -> ProjectResponse:
        conn = get_connection()
        cursor = conn.cursor()
        proj_id = f"proj_{uuid.uuid4().hex[:10]}"
        now = datetime.utcnow().isoformat()

        cursor.execute("""
        INSERT INTO projects (
            id, user_id, name, product_url, product_name, brand, price, product_description,
            product_features, product_images, selected_image, target_audience, brand_tone,
            generated_copies, selected_copy_index, selected_template_id, selected_format,
            banner_id, banner_url, banner_base64, status, downloads_count, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
        """, (
            proj_id,
            user_id,
            sanitize_text(data.name, 160),
            data.product_url or "",
            sanitize_text(data.product_name, 200),
            sanitize_text(data.brand or "", 120),
            data.price or "",
            sanitize_text(data.product_description or "", 2000),
            json.dumps(data.product_features or []),
            json.dumps(data.product_images or []),
            data.selected_image or "",
            data.target_audience or "",
            data.brand_tone or "Confident & modern",
            json.dumps(data.generated_copies or []),
            data.selected_copy_index or 0,
            data.selected_template_id or "product_focus",
            data.selected_format or "1080x1080",
            data.banner_id or "",
            data.banner_url or "",
            data.banner_base64 or "",
            data.status or "Ready",
            now,
            now
        ))

        # Record notification
        notif_id = str(uuid.uuid4())
        cursor.execute("""
        INSERT INTO notifications (id, user_id, type, title, message, read, link, created_at)
        VALUES (?, ?, 'project_saved', 'Project Saved', ?, 0, '/projects', ?)
        """, (notif_id, user_id, f"Project '{data.name}' was saved successfully.", now))

        conn.commit()
        conn.close()

        return self.get_project(proj_id, user_id=user_id)

    def update_project(self, project_id: str, data: ProjectUpdate, user_id: Optional[str] = None) -> Optional[ProjectResponse]:
        conn = get_connection()
        cursor = conn.cursor()
        if user_id:
            cursor.execute("SELECT * FROM projects WHERE id = ? AND user_id = ?", (project_id, user_id))
        else:
            cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        if not cursor.fetchone():
            conn.close()
            return None

        now = datetime.utcnow().isoformat()
        fields = []
        params = []

        if data.name is not None:
            fields.append("name = ?"); params.append(data.name)
        if data.product_name is not None:
            fields.append("product_name = ?"); params.append(data.product_name)
        if data.brand is not None:
            fields.append("brand = ?"); params.append(data.brand)
        if data.price is not None:
            fields.append("price = ?"); params.append(data.price)
        if data.product_description is not None:
            fields.append("product_description = ?"); params.append(data.product_description)
        if data.product_features is not None:
            fields.append("product_features = ?"); params.append(json.dumps(data.product_features))
        if data.product_images is not None:
            fields.append("product_images = ?"); params.append(json.dumps(data.product_images))
        if data.selected_image is not None:
            fields.append("selected_image = ?"); params.append(data.selected_image)
        if data.target_audience is not None:
            fields.append("target_audience = ?"); params.append(data.target_audience)
        if data.brand_tone is not None:
            fields.append("brand_tone = ?"); params.append(data.brand_tone)
        if data.generated_copies is not None:
            fields.append("generated_copies = ?"); params.append(json.dumps(data.generated_copies))
        if data.selected_copy_index is not None:
            fields.append("selected_copy_index = ?"); params.append(data.selected_copy_index)
        if data.selected_template_id is not None:
            fields.append("selected_template_id = ?"); params.append(data.selected_template_id)
        if data.selected_format is not None:
            fields.append("selected_format = ?"); params.append(data.selected_format)
        if data.banner_id is not None:
            fields.append("banner_id = ?"); params.append(data.banner_id)
        if data.banner_url is not None:
            fields.append("banner_url = ?"); params.append(data.banner_url)
        if data.banner_base64 is not None:
            fields.append("banner_base64 = ?"); params.append(data.banner_base64)
        if data.status is not None:
            fields.append("status = ?"); params.append(data.status)

        fields.append("updated_at = ?")
        params.append(now)
        params.append(project_id)

        sql = f"UPDATE projects SET {', '.join(fields)} WHERE id = ?"
        cursor.execute(sql, params)
        conn.commit()
        conn.close()

        return self.get_project(project_id, user_id=user_id)

    def duplicate_project(self, project_id: str, user_id: str = "default") -> Optional[ProjectResponse]:
        original = self.get_project(project_id, user_id=user_id)
        if not original:
            return None

        new_data = ProjectCreate(
            name=f"{original.name} (Copy)",
            product_url=original.product_url,
            product_name=original.product_name,
            brand=original.brand,
            price=original.price,
            product_description=original.product_description,
            product_features=original.product_features,
            product_images=original.product_images,
            selected_image=original.selected_image,
            target_audience=original.target_audience,
            brand_tone=original.brand_tone,
            generated_copies=original.generated_copies,
            selected_copy_index=original.selected_copy_index,
            selected_template_id=original.selected_template_id,
            selected_format=original.selected_format,
            banner_id=original.banner_id,
            banner_url=original.banner_url,
            banner_base64=original.banner_base64,
            status=original.status
        )
        return self.create_project(new_data, user_id=user_id)

    def delete_project(self, project_id: str, user_id: Optional[str] = None) -> bool:
        conn = get_connection()
        cursor = conn.cursor()
        if user_id:
            cursor.execute("DELETE FROM projects WHERE id = ? AND user_id = ?", (project_id, user_id))
        else:
            cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    def batch_delete_projects(self, project_ids: List[str], user_id: str = "default") -> int:
        if not project_ids:
            return 0
        conn = get_connection()
        cursor = conn.cursor()
        placeholders = ",".join("?" for _ in project_ids)
        cursor.execute(
            f"DELETE FROM projects WHERE user_id = ? AND id IN ({placeholders})",
            [user_id, *project_ids],
        )
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        return deleted

    def batch_update_status(self, project_ids: List[str], new_status: str, user_id: str = "default") -> int:
        if not project_ids:
            return 0
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat()
        placeholders = ",".join("?" for _ in project_ids)
        cursor.execute(
            f"UPDATE projects SET status = ?, updated_at = ? WHERE user_id = ? AND id IN ({placeholders})",
            [new_status, now, user_id, *project_ids],
        )
        updated = cursor.rowcount
        conn.commit()
        conn.close()
        return updated

    def record_download(self, banner_id: str, project_id: Optional[str] = None, fmt: Optional[str] = "PNG"):
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat()
        dl_id = str(uuid.uuid4())

        # 1. Log download
        cursor.execute("""
        INSERT INTO downloads_log (id, banner_id, project_id, format, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, (dl_id, banner_id, project_id or "", fmt or "PNG", now))

        # 2. Increment global counter
        cursor.execute("UPDATE analytics SET total_downloads = total_downloads + 1 WHERE id = 'global'")

        # 3. Increment project counter if provided
        if project_id:
            cursor.execute("UPDATE projects SET downloads_count = downloads_count + 1 WHERE id = ?", (project_id,))

        # 4. Create notification
        cursor.execute("""
        INSERT INTO notifications (id, type, title, message, read, link, created_at)
        VALUES (?, 'download_completed', 'Export Complete', ?, 0, '/projects', ?)
        """, (str(uuid.uuid4()), f"Creative asset '{banner_id}.png' downloaded successfully.", now))

        conn.commit()
        conn.close()

project_service = ProjectService()
