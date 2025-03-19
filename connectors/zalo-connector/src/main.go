package main

import (
	"bytes"
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"io/ioutil"
	"log"
	"net/http"
	"os"
	"os/signal"
	"sync"
	"syscall"
	"time"
)

// Config represents the application configuration
type Config struct {
	Port               string `json:"port"`
	BackendURL         string `json:"backend_url"`
	BackendAPIKey      string `json:"backend_api_key"`
	ZaloAppID          string `json:"zalo_app_id"`
	ZaloAppSecret      string `json:"zalo_app_secret"`
	ZaloAccessToken    string `json:"zalo_access_token"`
	ZaloRefreshToken   string `json:"zalo_refresh_token"`
	ZaloWebhookSecret  string `json:"zalo_webhook_secret"`
	LogLevel           string `json:"log_level"`
}

// ZaloMessage represents a message received from Zalo
type ZaloMessage struct {
	AppID       string    `json:"app_id"`
	ReceiverID  string    `json:"receiver_id"`
	SenderID    string    `json:"sender_id"`
	EventName   string    `json:"event_name"`
	Timestamp   int64     `json:"timestamp"`
	Message     Message   `json:"message"`
	Attachments []string  `json:"attachments,omitempty"`
}

// Message represents the content of a message
type Message struct {
	Text      string `json:"text,omitempty"`
	MsgID     string `json:"msg_id,omitempty"`
	Timestamp int64  `json:"timestamp,omitempty"`
}

// BackendMessage represents a message to be sent to the backend
type BackendMessage struct {
	Source      string                 `json:"source"`
	ExternalID  string                 `json:"external_id"`
	SenderID    string                 `json:"sender_id"`
	RecipientID string                 `json:"recipient_id"`
	Content     string                 `json:"content"`
	Type        string                 `json:"type"`
	Timestamp   int64                  `json:"timestamp"`
	Metadata    map[string]interface{} `json:"metadata,omitempty"`
}

var (
	config Config
	mu     sync.Mutex
)

func main() {
	// Parse command line arguments
	configPath := flag.String("config", "config.json", "Path to configuration file")
	flag.Parse()

	// Load configuration
	if err := loadConfig(*configPath, &config); err != nil {
		log.Fatalf("Failed to load configuration: %v", err)
	}

	// Initialize HTTP router
	router := http.NewServeMux()

	// Register handlers
	router.HandleFunc("/health", healthHandler)
	router.HandleFunc("/webhook", webhookHandler)

	// Create HTTP server
	server := &http.Server{
		Addr:         ":" + config.Port,
		Handler:      router,
		ReadTimeout:  5 * time.Second,
		WriteTimeout: 10 * time.Second,
		IdleTimeout:  120 * time.Second,
	}

	// Start server in a goroutine
	go func() {
		log.Printf("Starting Zalo connector on port %s", config.Port)
		if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			log.Fatalf("Failed to start server: %v", err)
		}
	}()

	// Wait for interrupt signal to gracefully shutdown
	quit := make(chan os.Signal, 1)
	signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
	<-quit

	log.Println("Shutting down server...")

	// Create deadline for shutdown
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	// Attempt to gracefully shutdown
	if err := server.Shutdown(ctx); err != nil {
		log.Fatalf("Server forced to shutdown: %v", err)
	}

	log.Println("Server exited gracefully")
}

// loadConfig loads the configuration from a file
func loadConfig(path string, cfg *Config) error {
	data, err := ioutil.ReadFile(path)
	if err != nil {
		return fmt.Errorf("failed to read config file: %w", err)
	}

	if err := json.Unmarshal(data, cfg); err != nil {
		return fmt.Errorf("failed to parse config: %w", err)
	}

	// Apply environment variables if they exist
	if port := os.Getenv("PORT"); port != "" {
		cfg.Port = port
	}
	if backendURL := os.Getenv("BACKEND_URL"); backendURL != "" {
		cfg.BackendURL = backendURL
	}
	if backendAPIKey := os.Getenv("BACKEND_API_KEY"); backendAPIKey != "" {
		cfg.BackendAPIKey = backendAPIKey
	}
	if zaloAppID := os.Getenv("ZALO_APP_ID"); zaloAppID != "" {
		cfg.ZaloAppID = zaloAppID
	}
	if zaloAppSecret := os.Getenv("ZALO_APP_SECRET"); zaloAppSecret != "" {
		cfg.ZaloAppSecret = zaloAppSecret
	}
	if zaloAccessToken := os.Getenv("ZALO_ACCESS_TOKEN"); zaloAccessToken != "" {
		cfg.ZaloAccessToken = zaloAccessToken
	}
	if zaloRefreshToken := os.Getenv("ZALO_REFRESH_TOKEN"); zaloRefreshToken != "" {
		cfg.ZaloRefreshToken = zaloRefreshToken
	}
	if zaloWebhookSecret := os.Getenv("ZALO_WEBHOOK_SECRET"); zaloWebhookSecret != "" {
		cfg.ZaloWebhookSecret = zaloWebhookSecret
	}

	return nil
}

// healthHandler handles health check requests
func healthHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	response := map[string]interface{}{
		"status":    "ok",
		"service":   "zalo-connector",
		"timestamp": time.Now().Unix(),
	}

	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusOK)
	json.NewEncoder(w).Encode(response)
}

// webhookHandler handles webhook requests from Zalo
func webhookHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	// TODO: Verify webhook signature using config.ZaloWebhookSecret

	// Read request body
	body, err := ioutil.ReadAll(r.Body)
	if err != nil {
		log.Printf("Failed to read request body: %v", err)
		http.Error(w, "Failed to read request", http.StatusInternalServerError)
		return
	}

	// Parse Zalo message
	var zaloMsg ZaloMessage
	if err := json.Unmarshal(body, &zaloMsg); err != nil {
		log.Printf("Failed to parse Zalo message: %v", err)
		http.Error(w, "Invalid request format", http.StatusBadRequest)
		return
	}

	// Process the message based on event type
	switch zaloMsg.EventName {
	case "user_send_text":
		// Handle text message
		handleTextMessage(zaloMsg)
	case "user_send_image":
		// Handle image message
		handleImageMessage(zaloMsg)
	case "user_send_sticker":
		// Handle sticker message
		handleStickerMessage(zaloMsg)
	default:
		log.Printf("Unhandled event type: %s", zaloMsg.EventName)
	}

	// Acknowledge receipt of the webhook
	w.WriteHeader(http.StatusOK)
	fmt.Fprint(w, "OK")
}

// handleTextMessage processes a text message from Zalo
func handleTextMessage(msg ZaloMessage) {
	// Convert to backend message format
	backendMsg := BackendMessage{
		Source:      "zalo",
		ExternalID:  msg.Message.MsgID,
		SenderID:    msg.SenderID,
		RecipientID: msg.ReceiverID,
		Content:     msg.Message.Text,
		Type:        "text",
		Timestamp:   msg.Timestamp,
		Metadata: map[string]interface{}{
			"zalo_app_id": msg.AppID,
			"event_name":  msg.EventName,
		},
	}

	// Send to backend
	sendToBackend(backendMsg)
}

// handleImageMessage processes an image message from Zalo
func handleImageMessage(msg ZaloMessage) {
	// Convert to backend message format
	backendMsg := BackendMessage{
		Source:      "zalo",
		ExternalID:  msg.Message.MsgID,
		SenderID:    msg.SenderID,
		RecipientID: msg.ReceiverID,
		Content:     "Image received", // Placeholder, actual image handling will be more complex
		Type:        "image",
		Timestamp:   msg.Timestamp,
		Metadata: map[string]interface{}{
			"zalo_app_id": msg.AppID,
			"event_name":  msg.EventName,
			"attachments": msg.Attachments,
		},
	}

	// Send to backend
	sendToBackend(backendMsg)
}

// handleStickerMessage processes a sticker message from Zalo
func handleStickerMessage(msg ZaloMessage) {
	// Convert to backend message format
	backendMsg := BackendMessage{
		Source:      "zalo",
		ExternalID:  msg.Message.MsgID,
		SenderID:    msg.SenderID,
		RecipientID: msg.ReceiverID,
		Content:     "Sticker received", // Placeholder
		Type:        "sticker",
		Timestamp:   msg.Timestamp,
		Metadata: map[string]interface{}{
			"zalo_app_id": msg.AppID,
			"event_name":  msg.EventName,
		},
	}

	// Send to backend
	sendToBackend(backendMsg)
}

// sendToBackend sends a message to the backend
func sendToBackend(msg BackendMessage) {
	// Convert message to JSON
	jsonData, err := json.Marshal(msg)
	if err != nil {
		log.Printf("Failed to marshal backend message: %v", err)
		return
	}

	// Create HTTP request
	req, err := http.NewRequest("POST", config.BackendURL+"/api/v1/messages/webhook", bytes.NewBuffer(jsonData))
	if err != nil {
		log.Printf("Failed to create HTTP request: %v", err)
		return
	}

	// Set headers
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("X-API-Key", config.BackendAPIKey)

	// Send request
	client := &http.Client{Timeout: 10 * time.Second}
	resp, err := client.Do(req)
	if err != nil {
		log.Printf("Failed to send message to backend: %v", err)
		return
	}
	defer resp.Body.Close()

	// Check response
	if resp.StatusCode != http.StatusOK {
		respBody, _ := ioutil.ReadAll(resp.Body)
		log.Printf("Backend responded with non-OK status: %d, body: %s", resp.StatusCode, string(respBody))
		return
	}

	log.Printf("Successfully sent message to backend: %s", msg.ExternalID)
}