# File: models/cms_models.py – Complete CMS Model Set

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, MetaData
from sqlalchemy.dialects.postgresql import JSONB, BYTEA
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
from extensions import db

CMSBase = declarative_base(metadata=MetaData(schema="publishing"))


class CMSUser(CMSBase):
    __tablename__ = 'cms_users'
    __table_args__ = (
        {'schema': 'publishing'}
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    role = db.Column(db.String(50), nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)  # Store hashed password
    webauthn_credentials = db.Column(db.JSON, nullable=True, default=lambda: [])  # Store WebAuthn credentials
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)

    def set_password(self, password):
        """Hash and set the user's password."""
        from bcrypt import hashpw, gensalt
        self.password_hash = hashpw(password.encode('utf-8'), gensalt()).decode('utf-8')

    def check_password(self, password):
        """Check if the provided password matches the stored hash."""
        from bcrypt import checkpw
        return checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))

    def add_webauthn_credential(self, credential):
        """Add a WebAuthn credential to the user's list."""
        credentials = self.webauthn_credentials or []
        credentials.append(credential)
        self.webauthn_credentials = credentials

    def __repr__(self):
        return f'<CMSUser {self.email}>'


class CMSUserSession(CMSBase):
    __tablename__ = 'cms_user_session'
    __table_args__ = (
        {'schema': 'publishing'}
    )

    state_id = db.Column(db.String(36), primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('publishing.cms_users.id'), nullable=False, index=True)
    state_data = db.Column(BYTEA, nullable=False)  # 🔥 This must be BYTEA
    misc_info = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    # Relationships
    user = db.relationship('CMSUser', backref='cms_user_sessions')


class CMSContentType(db.Model):
    __tablename__ = 'cms_content_types'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
    schema_json = Column(JSONB)
    is_dynamic = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSContent(db.Model):
    __tablename__ = 'cms_contents'

    id = Column(Integer, primary_key=True)
    type_id = Column(Integer, ForeignKey('cms_content_types.id'))
    author_id = Column(Integer, ForeignKey('cms_users.id'))
    title = Column(String(255))
    body = Column(Text)
    status = Column(String(20))
    version = Column(Integer, default=1)
    linked_entity_type = Column(String(50))
    linked_entity_id = Column(Integer)
    metadata_json = Column(JSONB)
    published_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


class CMSVersion(db.Model):
    __tablename__ = 'cms_versions'

    id = Column(Integer, primary_key=True)
    content_id = Column(Integer, ForeignKey('cms_contents.id', ondelete='CASCADE'))
    version_number = Column(Integer)
    content_json = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSEvent(db.Model):
    __tablename__ = 'cms_events'

    id = Column(Integer, primary_key=True)
    event_type = Column(String(50))
    content_id = Column(Integer, ForeignKey('cms_contents.id', ondelete='CASCADE'))
    timestamp = Column(DateTime, default=datetime.utcnow)
    triggered_by = Column(Integer, ForeignKey('cms_users.id'))
    payload_json = Column(JSONB)


class CMSLink(db.Model):
    __tablename__ = 'cms_links'

    id = Column(Integer, primary_key=True)
    content_id = Column(Integer, ForeignKey('cms_contents.id', ondelete='CASCADE'))
    reference_type = Column(String(50))
    reference_id = Column(Integer)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSAsset(db.Model):
    __tablename__ = 'cms_assets'

    id = Column(Integer, primary_key=True)
    url = Column(Text, nullable=False)
    type = Column(String(50))
    prompt = Column(Text)
    generated_by_ai = Column(Boolean, default=False)
    content_id = Column(Integer, ForeignKey('cms_contents.id', ondelete='SET NULL'))
    reference_type = Column(String(50))
    reference_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSAssetTag(db.Model):
    __tablename__ = 'cms_assets_tags'

    id = Column(Integer, primary_key=True)
    asset_id = Column(Integer, ForeignKey('cms_assets.id', ondelete='CASCADE'))
    tag = Column(String(100))
    confidence = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSFeed(db.Model):
    __tablename__ = 'cms_feeds'

    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    source_type = Column(String(50))
    format = Column(String(20))
    target_entity = Column(String(50))
    destination_table = Column(String(50))
    schedule_cron = Column(String(50))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSFeedJob(db.Model):
    __tablename__ = 'cms_feed_jobs'

    id = Column(Integer, primary_key=True)
    feed_id = Column(Integer, ForeignKey('cms_feeds.id'))
    status = Column(String(20))
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    summary_json = Column(JSONB)
    error_log = Column(Text)


class CMSFeedMapping(db.Model):
    __tablename__ = 'cms_feed_mappings'

    id = Column(Integer, primary_key=True)
    feed_id = Column(Integer, ForeignKey('cms_feeds.id'))
    source_field = Column(String(100))
    destination_column = Column(String(100))
    transform_rule = Column(Text)
    is_required = Column(Boolean, default=False)


class CMSFeedLog(db.Model):
    __tablename__ = 'cms_feed_logs'

    id = Column(Integer, primary_key=True)
    feed_job_id = Column(Integer, ForeignKey('cms_feed_jobs.id'))
    record_id = Column(Integer)
    record_type = Column(String(50))
    change_type = Column(String(20))
    details_json = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSExportFeed(db.Model):
    __tablename__ = 'cms_export_feeds'

    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    entity_type = Column(String(50))
    format = Column(String(20))
    destination_type = Column(String(50))
    destination_target = Column(Text)
    schedule_cron = Column(String(50))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSExportJob(db.Model):
    __tablename__ = 'cms_export_jobs'

    id = Column(Integer, primary_key=True)
    export_feed_id = Column(Integer, ForeignKey('cms_export_feeds.id'))
    status = Column(String(20))
    generated_at = Column(DateTime)
    sent_at = Column(DateTime)
    record_count = Column(Integer)
    file_url = Column(Text)
    summary_json = Column(JSONB)
    error_log = Column(Text)


class CMSComment(db.Model):
    __tablename__ = 'cms_comments'

    id = Column(Integer, primary_key=True)
    content_id = Column(Integer, ForeignKey('cms_contents.id', ondelete='CASCADE'))
    user_id = Column(Integer, ForeignKey('cms_users.id'))
    comment = Column(Text)
    commented_at = Column(DateTime, default=datetime.utcnow)


class CMSAuditLog(db.Model):
    __tablename__ = 'cms_audit_logs'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('cms_users.id'))
    action = Column(String(50))
    entity_type = Column(String(50))
    entity_id = Column(Integer)
    summary = Column(Text)
    meta_data = Column(JSONB)
    timestamp = Column(DateTime, default=datetime.utcnow)


class CMSNotification(db.Model):
    __tablename__ = 'cms_notifications'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('cms_users.id'))
    message = Column(Text)
    link = Column(Text)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSTemplate(db.Model):
    __tablename__ = 'cms_templates'

    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    type = Column(String(50))
    body = Column(Text)
    variables = Column(JSONB)
    created_by = Column(Integer, ForeignKey('cms_users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSAIPrompt(db.Model):
    __tablename__ = 'cms_ai_prompts'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('cms_users.id'))
    content_id = Column(Integer, ForeignKey('cms_contents.id'))
    prompt = Column(Text)
    type = Column(String(50))
    model_used = Column(String(50))
    response_json = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSSetting(db.Model):
    __tablename__ = 'cms_settings'

    key = Column(String(100), primary_key=True)
    value = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow)


class CMSWebhook(db.Model):
    __tablename__ = 'cms_webhooks'

    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    event_type = Column(String(50))
    url = Column(Text)
    headers = Column(JSONB)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSPermission(db.Model):
    __tablename__ = 'cms_permissions'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('cms_users.id'))
    scope_type = Column(String(50))
    scope_id = Column(Integer)
    permission = Column(String(50))
    granted_by = Column(Integer, ForeignKey('cms_users.id'))
    granted_at = Column(DateTime, default=datetime.utcnow)


class CMSProject(db.Model):
    __tablename__ = 'cms_projects'
    __table_args__ = {'schema': 'publishing'}

    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False)
    description = Column(Text)
    status = Column(String(30))
    created_by = Column(Integer, ForeignKey('cms_users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime)


class CMSProjectAsset(db.Model):
    """Asset linked to a project: either CMS content (content_id) or catalog entity (entity_type + entity_id)."""
    __tablename__ = 'cms_project_assets'

    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey('cms_projects.id', ondelete='CASCADE'), nullable=False)
    content_id = Column(Integer, ForeignKey('cms_contents.id'), nullable=True)
    version_id = Column(Integer, ForeignKey('cms_versions.id'), nullable=True)
    # Catalog entity reference: entity_type in ('catalog','category','product','sku'), entity_id = primary key
    entity_type = Column(String(50), nullable=True)
    entity_id = Column(Integer, nullable=True)
    is_locked = Column(Boolean, default=False)
    locked_by = Column(Integer, ForeignKey('cms_users.id'), nullable=True)
    locked_at = Column(DateTime, nullable=True)
    last_edited_at = Column(DateTime, nullable=True)
    status = Column(String(30), nullable=True)


class CMSProjectLog(db.Model):
    __tablename__ = 'cms_project_logs'

    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey('cms_projects.id'))
    user_id = Column(Integer, ForeignKey('cms_users.id'))
    action = Column(String(50))
    message = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)


class CMSProjectMember(db.Model):
    """Project members / assignees (user_id, role on project)."""
    __tablename__ = 'cms_project_members'
    __table_args__ = {'schema': 'publishing'}

    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey('cms_projects.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(Integer, ForeignKey('cms_users.id'), nullable=False)
    role = Column(String(50), nullable=False)  # e.g. editor, viewer, approver
    added_at = Column(DateTime, default=datetime.utcnow)
    added_by = Column(Integer, ForeignKey('cms_users.id'), nullable=True)


class CMSPublishSchedule(db.Model):
    """Scheduled publish or unpublish (entity_type, entity_id, action, scheduled_at, applied_at)."""
    __tablename__ = 'cms_publish_schedule'
    __table_args__ = {'schema': 'publishing'}

    id = Column(Integer, primary_key=True)
    entity_type = Column(String(50), nullable=False)  # catalog, category, product
    entity_id = Column(Integer, nullable=False)
    action = Column(String(20), nullable=False)  # publish, unpublish
    scheduled_at = Column(DateTime, nullable=False)
    applied_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class CMSLock(db.Model):
    """Lock on an asset: either CMS content (content_id) or catalog entity (entity_type + entity_id)."""
    __tablename__ = 'cms_locks'

    id = Column(Integer, primary_key=True)
    content_id = Column(Integer, ForeignKey('cms_contents.id'), nullable=True)
    entity_type = Column(String(50), nullable=True)  # 'catalog','category','product','sku'
    entity_id = Column(Integer, nullable=True)
    locked_by = Column(Integer, ForeignKey('cms_users.id'), nullable=True)
    project_id = Column(Integer, ForeignKey('cms_projects.id'), nullable=True)
    status = Column(String(20), default='active')
    acquired_at = Column(DateTime, nullable=True)
    released_at = Column(DateTime, nullable=True)
