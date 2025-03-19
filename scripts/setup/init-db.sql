-- Xóa database nếu đã tồn tại (cẩn thận nếu có dữ liệu)
DROP DATABASE IF EXISTS zaloai;

-- Tạo database mới
CREATE DATABASE zaloai;

-- Kết nối đến database
\c zaloai;

-- Tạo các extension cần thiết
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Tạo role cho ứng dụng
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'zaloai') THEN
        CREATE ROLE zaloai WITH LOGIN PASSWORD '123';
    END IF;
END
$$;

-- Cấp quyền cho role
GRANT ALL PRIVILEGES ON DATABASE zaloai TO zaloai;

-- Tạo schema và cấp quyền
CREATE SCHEMA IF NOT EXISTS public;
GRANT ALL PRIVILEGES ON SCHEMA public TO zaloai;

-- Đảm bảo owner của database là zaloai
ALTER DATABASE zaloai OWNER TO zaloai;

-- Table: users
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    role VARCHAR(50) DEFAULT 'user',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Table: zalo_users
CREATE TABLE IF NOT EXISTS zalo_users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    zalo_id VARCHAR(100) UNIQUE NOT NULL,
    display_name VARCHAR(255),
    avatar VARCHAR(255),
    user_id UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Table: conversations
CREATE TABLE IF NOT EXISTS conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(255),
    user_id UUID REFERENCES users(id),
    zalo_user_id UUID REFERENCES zalo_users(id),
    status VARCHAR(50) DEFAULT 'active',
    last_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Table: messages
CREATE TABLE IF NOT EXISTS messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    content TEXT NOT NULL,
    sender_type VARCHAR(50) NOT NULL,
    sender_id UUID NOT NULL,
    conversation_id UUID REFERENCES conversations(id),
    status VARCHAR(50) DEFAULT 'delivered',
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Table: intents
CREATE TABLE IF NOT EXISTS intents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    confidence FLOAT,
    message_id UUID REFERENCES messages(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Table: entities
CREATE TABLE IF NOT EXISTS entities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    type VARCHAR(100) NOT NULL,
    value VARCHAR(255) NOT NULL,
    confidence FLOAT,
    message_id UUID REFERENCES messages(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Table: feedback
CREATE TABLE IF NOT EXISTS feedback (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rating INTEGER NOT NULL,
    comment TEXT,
    message_id UUID REFERENCES messages(id),
    user_id UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Table: ml_models
CREATE TABLE IF NOT EXISTS ml_models (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    version VARCHAR(50) NOT NULL,
    description TEXT,
    service_type VARCHAR(100) NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Tạo indexes
CREATE INDEX IF NOT EXISTS idx_zalo_users_user_id ON zalo_users(user_id);
CREATE INDEX IF NOT EXISTS idx_conversations_user_id ON conversations(user_id);
CREATE INDEX IF NOT EXISTS idx_conversations_zalo_user_id ON conversations(zalo_user_id);
CREATE INDEX IF NOT EXISTS idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_messages_sender_id ON messages(sender_id);
CREATE INDEX IF NOT EXISTS idx_intents_message_id ON intents(message_id);
CREATE INDEX IF NOT EXISTS idx_entities_message_id ON entities(message_id);
CREATE INDEX IF NOT EXISTS idx_feedback_message_id ON feedback(message_id);
CREATE INDEX IF NOT EXISTS idx_feedback_user_id ON feedback(user_id);

-- Tạo một admin user mặc định (password: admin123)
INSERT INTO users (email, username, password, first_name, last_name, role)
VALUES ('admin@zaloai.com', 'admin', '$2a$10$tQNdO02iUvqzQtfcdUIL9.2QL6ErS.GwGTYFR3nPdSrC2VEJWWyoy', 'Admin', 'User', 'admin')
ON CONFLICT (email) DO NOTHING; 