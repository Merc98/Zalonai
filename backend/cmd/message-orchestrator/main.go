package main

import (
	"context"
	"flag"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"zalo-ai-assistant/backend/internal/database"
	"zalo-ai-assistant/backend/internal/logger"
	"zalo-ai-assistant/backend/pkg/config"

	"github.com/gin-gonic/gin"
	"go.uber.org/zap"
)

func main() {
	// Parse command line flags
	configPath := flag.String("config", "", "Path to configuration file")
	flag.Parse()

	// Load configuration
	cfg, err := config.LoadConfig(*configPath)
	if err != nil {
		panic("Failed to load configuration: " + err.Error())
	}

	// Initialize logger
	if err := logger.InitLogger(logger.Config{
		Level: cfg.Log.Level,
		File:  cfg.Log.File,
	}); err != nil {
		panic("Failed to initialize logger: " + err.Error())
	}
	defer logger.Log.Sync()

	// Set Gin mode based on configuration
	switch cfg.Server.Mode {
	case "production":
		gin.SetMode(gin.ReleaseMode)
	case "test":
		gin.SetMode(gin.TestMode)
	default:
		gin.SetMode(gin.DebugMode)
	}

	// Connect to database
	_, err = database.NewPostgresDB(cfg.Database)
	if err != nil {
		logger.Fatal("Failed to connect to database", zap.Error(err))
	}

	// TODO: Initialize Kafka connection
	// This will be used for asynchronous message processing

	// TODO: Initialize Redis connection
	// This will be used for caching and pub/sub

	// Create a new Gin router
	router := gin.New()

	// Add middleware
	router.Use(gin.Recovery())
	router.Use(loggerMiddleware())

	// Health check
	router.GET("/health", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{
			"status":    "ok",
			"service":   "message-orchestrator",
			"timestamp": time.Now().Unix(),
		})
	})

	// Message API endpoints
	v1 := router.Group("/api/v1")
	{
		// Public endpoints (still require API key but not user authentication)
		messages := v1.Group("/messages")
		{
			messages.POST("/webhook", handleWebhook)
			messages.POST("/", handleCreateMessage)
			messages.GET("/:id", handleGetMessage)
			messages.GET("/", handleListMessages)
		}

		conversations := v1.Group("/conversations")
		{
			conversations.GET("/", handleListConversations)
			conversations.GET("/:id", handleGetConversation)
			conversations.GET("/:id/messages", handleGetConversationMessages)
			conversations.POST("/:id/reply", handleSendReply)
		}
	}

	// Create HTTP server
	srv := &http.Server{
		Addr:         cfg.Server.Host + ":" + cfg.Server.Port,
		Handler:      router,
		ReadTimeout:  time.Duration(cfg.Server.ReadTimeout) * time.Second,
		WriteTimeout: time.Duration(cfg.Server.WriteTimeout) * time.Second,
	}

	// Start server in a goroutine
	go func() {
		logger.Info("Starting Message Orchestrator server", zap.String("addr", srv.Addr))
		if err := srv.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			logger.Fatal("Failed to start server", zap.Error(err))
		}
	}()

	// TODO: Start Kafka consumer in a goroutine

	// Wait for interrupt signal to gracefully shutdown the server
	quit := make(chan os.Signal, 1)
	signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
	<-quit

	logger.Info("Shutting down server...")

	// Create deadline for shutdown
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	// Shutdown server
	if err := srv.Shutdown(ctx); err != nil {
		logger.Fatal("Server forced to shutdown", zap.Error(err))
	}

	logger.Info("Server exited gracefully")
}

// Middleware for logging requests
func loggerMiddleware() gin.HandlerFunc {
	return func(c *gin.Context) {
		start := time.Now()
		path := c.Request.URL.Path
		method := c.Request.Method

		// Process request
		c.Next()

		// Log after request
		latency := time.Since(start)
		statusCode := c.Writer.Status()
		clientIP := c.ClientIP()

		logger.Info("Request processed",
			zap.String("method", method),
			zap.String("path", path),
			zap.Int("status", statusCode),
			zap.String("ip", clientIP),
			zap.Duration("latency", latency),
		)
	}
}

// Handler for receiving messages from external platforms via webhook
func handleWebhook(c *gin.Context) {
	// TODO: Implement webhook handler
	// 1. Verify webhook signature/authentication
	// 2. Extract message data
	// 3. Create message in database
	// 4. Send message to Kafka for processing
	// 5. Return acknowledgement

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"status": "success",
		"message": "Webhook received",
	})
}

// Handler for creating a new message
func handleCreateMessage(c *gin.Context) {
	// TODO: Implement message creation
	// 1. Extract message data from request
	// 2. Create message in database
	// 3. Send message to Kafka for processing
	// 4. Return created message

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"id": "msg-123",
		"status": "pending",
		"created_at": time.Now(),
	})
}

// Handler for getting a message by ID
func handleGetMessage(c *gin.Context) {
	id := c.Param("id")
	// TODO: Implement get message logic
	// 1. Get message from database
	// 2. Return message data

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"id": id,
		"content": "Hello, how can I help you?",
		"status": "completed",
		"created_at": time.Now().Add(-1 * time.Hour),
	})
}

// Handler for listing messages with filtering
func handleListMessages(c *gin.Context) {
	// TODO: Implement list messages logic
	// 1. Parse query parameters (pagination, filters)
	// 2. Query messages from database
	// 3. Return message list

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"messages": []gin.H{
			{
				"id": "msg-123",
				"content": "Hello, how can I help you?",
				"status": "completed",
				"created_at": time.Now().Add(-1 * time.Hour),
			},
			{
				"id": "msg-124",
				"content": "I need help with my account",
				"status": "pending",
				"created_at": time.Now().Add(-30 * time.Minute),
			},
		},
		"total": 2,
		"page": 1,
		"per_page": 10,
	})
}

// Handler for listing conversations
func handleListConversations(c *gin.Context) {
	// TODO: Implement list conversations logic
	// 1. Parse query parameters (pagination, filters)
	// 2. Query conversations from database
	// 3. Return conversation list

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"conversations": []gin.H{
			{
				"id": "conv-123",
				"title": "Support Request #1",
				"last_message": "Hello, how can I help you?",
				"updated_at": time.Now().Add(-1 * time.Hour),
			},
			{
				"id": "conv-124",
				"title": "Support Request #2",
				"last_message": "I need help with my account",
				"updated_at": time.Now().Add(-30 * time.Minute),
			},
		},
		"total": 2,
		"page": 1,
		"per_page": 10,
	})
}

// Handler for getting a conversation by ID
func handleGetConversation(c *gin.Context) {
	id := c.Param("id")
	// TODO: Implement get conversation logic
	// 1. Get conversation from database
	// 2. Return conversation data

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"id": id,
		"title": "Support Request #1",
		"last_message": "Hello, how can I help you?",
		"created_at": time.Now().Add(-2 * time.Hour),
		"updated_at": time.Now().Add(-1 * time.Hour),
		"participants": []gin.H{
			{
				"id": "user-123",
				"name": "John Doe",
				"role": "customer",
			},
			{
				"id": "bot-1",
				"name": "Support Bot",
				"role": "assistant",
			},
		},
	})
}

// Handler for getting messages in a conversation
func handleGetConversationMessages(c *gin.Context) {
	id := c.Param("id")
	// TODO: Implement get conversation messages logic
	// 1. Get conversation from database
	// 2. Get messages for conversation from database
	// 3. Return message list

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"conversation_id": id,
		"messages": []gin.H{
			{
				"id": "msg-123",
				"sender_id": "user-123",
				"content": "Hello, I need help",
				"created_at": time.Now().Add(-2 * time.Hour),
			},
			{
				"id": "msg-124",
				"sender_id": "bot-1",
				"content": "Hello, how can I help you?",
				"created_at": time.Now().Add(-1 * time.Hour),
			},
		},
		"total": 2,
	})
}

// Handler for sending a reply to a conversation
func handleSendReply(c *gin.Context) {
	id := c.Param("id")
	// TODO: Implement send reply logic
	// 1. Validate request data
	// 2. Get conversation from database
	// 3. Create new message in database
	// 4. Send message to Kafka for processing and delivery
	// 5. Return created message

	// Placeholder response
	c.JSON(http.StatusOK, gin.H{
		"id": "msg-125",
		"conversation_id": id,
		"content": "I'll help you with your account issue",
		"status": "pending",
		"created_at": time.Now(),
	})
} 