package com.yunusai.mobile

import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import androidx.recyclerview.widget.LinearLayoutManager
import com.yunusai.mobile.databinding.ActivityMainBinding
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.IOException

class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private lateinit var adapter: MessageAdapter
    private val client = OkHttpClient()
    private val messages = mutableListOf(
        ChatMessage("Merhaba! Ben Yunus AI mobil. Hazırım.", false)
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        adapter = MessageAdapter(messages)
        binding.recyclerView.layoutManager = LinearLayoutManager(this)
        binding.recyclerView.adapter = adapter

        binding.serverInput.setText("http://192.168.1.10:8000")

        binding.sendButton.setOnClickListener {
            val text = binding.messageInput.text.toString().trim()
            if (text.isEmpty()) return@setOnClickListener

            addMessage(ChatMessage(text, true))
            binding.messageInput.setText("")
            sendToServer(text)
        }
    }

    private fun addMessage(message: ChatMessage) {
        messages.add(message)
        adapter.notifyItemInserted(messages.lastIndex)
        binding.recyclerView.scrollToPosition(messages.lastIndex)
    }

    private fun sendToServer(message: String) {
        val serverUrl = binding.serverInput.text.toString().trim().trimEnd('/')
        val json = JSONObject().apply {
            put("message", message)
        }

        val body = json.toString()
            .toRequestBody("application/json; charset=utf-8".toMediaType())

        val request = Request.Builder()
            .url("$serverUrl/chat")
            .post(body)
            .build()

        Thread {
            try {
                client.newCall(request).execute().use { response ->
                    val responseText = response.body?.string().orEmpty()
                    val answer = if (response.isSuccessful) {
                        JSONObject(responseText).optString("answer", "Boş cevap")
                    } else {
                        "Sunucu hatası: ${response.code}"
                    }

                    runOnUiThread {
                        addMessage(ChatMessage(answer, false))
                    }
                }
            } catch (exc: IOException) {
                runOnUiThread {
                    addMessage(ChatMessage("Bağlantı hatası: ${exc.message}", false))
                }
            } catch (exc: Exception) {
                runOnUiThread {
                    addMessage(ChatMessage("Beklenmeyen hata: ${exc.message}", false))
                }
            }
        }.start()
    }
}
