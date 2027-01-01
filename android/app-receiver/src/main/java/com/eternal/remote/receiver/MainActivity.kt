package com.eternal.remote.receiver

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val Black = Color(0xFF101010)
private val Panel = Color(0xFF1C1C1C)
private val Gold = Color(0xFFD8B45A)
private val Muted = Color(0xFFB9B9B9)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { ReceiverApp() }
    }
}

@Composable
private fun ReceiverApp() {
    var showRequest by remember { mutableStateOf(false) }
    var status by remember { mutableStateOf("Controller နှင့် မချိတ်ဆက်ရသေးပါ") }

    MaterialTheme {
        Surface(
            modifier = Modifier.fillMaxSize(),
            color = Black
        ) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .systemBarsPadding()
                    .padding(horizontal = 22.dp, vertical = 24.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Spacer(Modifier.height(36.dp))
                Text(
                    "TOGETHER WATCH",
                    color = Gold,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 2.sp
                )
                Spacer(Modifier.height(22.dp))
                Text(
                    "တူတူကြည့်မယ်",
                    color = Color.White,
                    fontSize = 27.sp,
                    fontWeight = FontWeight.Bold,
                    maxLines = 1,
                    softWrap = false
                )
                Spacer(Modifier.height(12.dp))
                Text(
                    "RECEIVER DEVICE",
                    color = Muted,
                    fontSize = 12.sp,
                    letterSpacing = 1.sp
                )
                Spacer(Modifier.height(42.dp))

                Card(
                    colors = CardDefaults.cardColors(containerColor = Panel),
                    shape = RoundedCornerShape(20.dp),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(Modifier.padding(22.dp)) {
                        Text("CONNECTION STATUS", color = Muted, fontSize = 11.sp)
                        Spacer(Modifier.height(12.dp))
                        Text(
                            status,
                            color = Gold,
                            fontSize = 16.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                        Spacer(Modifier.height(12.dp))
                        Text(
                            "သင့်ဖုန်းကို ချိတ်ဆက်အသုံးပြုရန် သင်ကိုယ်တိုင် ခွင့်ပြုချက်ပေးရပါမည်။",
                            color = Muted,
                            fontSize = 13.sp,
                            lineHeight = 20.sp
                        )
                    }
                }

                Spacer(Modifier.height(28.dp))
                Button(
                    onClick = { showRequest = true },
                    colors = ButtonDefaults.buttonColors(
                        containerColor = Gold,
                        contentColor = Black
                    ),
                    shape = RoundedCornerShape(14.dp),
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(54.dp)
                ) {
                    Text(
                        "ခွင့်ပြုချက်တောင်းခံမှု စစ်ဆေးရန်",
                        fontSize = 14.sp,
                        fontWeight = FontWeight.Bold
                    )
                }

                Spacer(Modifier.weight(1f))
                Text(
                    "သင်ခွင့်ပြုမှသာ Session စတင်နိုင်သည်။\nအချိန်မရွေး ရပ်တန့်နိုင်သည်။",
                    color = Muted,
                    fontSize = 11.sp,
                    textAlign = TextAlign.Center,
                    lineHeight = 18.sp
                )
            }

            if (showRequest) {
                AlertDialog(
                    onDismissRequest = { showRequest = false },
                    containerColor = Panel,
                    title = { Text("ခွင့်ပြုချက်", color = Gold) },
                    text = {
                        Text(
                            "လက်ရှိမှာ အမှန်တကယ် ချိတ်ဆက်လာသော Request မရှိသေးပါ။ Backend ချိတ်ဆက်ပြီးမှ Request ကို ဒီနေရာမှာ ပြသမည်။",
                            color = Color.White
                        )
                    },
                    confirmButton = {
                        TextButton(onClick = { showRequest = false }) {
                            Text("ပိတ်မည်", color = Gold)
                        }
                    }
                )
            }
        }
    }
}
