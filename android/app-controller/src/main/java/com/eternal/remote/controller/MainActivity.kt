package com.eternal.remote.controller

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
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
        setContent { ControllerApp() }
    }
}

private data class Feature(
    val number: String,
    val title: String,
    val description: String,
    val symbol: String
)

@Composable
private fun ControllerApp() {
    val features = listOf(
        Feature("01", "Device Pairing", "ဖုန်းနှစ်လုံး ချိတ်ဆက်ရန်", "⌁"),
        Feature("02", "Permission Request", "ခွင့်ပြုချက် တောင်းခံရန်", "◇"),
        Feature("03", "Screen Sharing", "ခွင့်ပြုထားသော Screen မျှဝေရန်", "▣"),
        Feature("04", "Private Gallery", "ကိုယ်တိုင်ရွေးထားသော Media", "▧"),
        Feature("05", "File Transfer", "ဖိုင်ရွေးချယ်ပြီး ပို့ရန်", "⇧"),
        Feature("06", "Together Watch", "Video Playback Sync", "▶")
    )
    var selected by remember { mutableStateOf<Feature?>(null) }

    MaterialTheme {
        Surface(
            modifier = Modifier.fillMaxSize(),
            color = Black
        ) {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .systemBarsPadding()
                    .padding(horizontal = 20.dp)
                    .padding(top = 18.dp, bottom = 12.dp)
            ) {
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
                Spacer(Modifier.height(6.dp))
                Text(
                    "Connected, Wherever You Are.",
                    color = Muted,
                    fontSize = 13.sp
                )
                Spacer(Modifier.height(22.dp))

                Card(
                    colors = CardDefaults.cardColors(containerColor = Panel),
                    shape = RoundedCornerShape(18.dp),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(Modifier.padding(18.dp)) {
                        Text("MY DEVICE", color = Muted, fontSize = 11.sp)
                        Spacer(Modifier.height(6.dp))
                        Text(
                            "Controller • OPPO A3",
                            color = Color.White,
                            fontSize = 17.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                        Spacer(Modifier.height(5.dp))
                        Text(
                            "Receiver မချိတ်ဆက်ရသေးပါ",
                            color = Gold,
                            fontSize = 12.sp
                        )
                    }
                }

                Spacer(Modifier.height(22.dp))
                Text(
                    "FEATURES",
                    color = Gold,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.5.sp
                )
                Spacer(Modifier.height(12.dp))

                LazyVerticalGrid(
                    columns = GridCells.Fixed(2),
                    modifier = Modifier.weight(1f),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    items(features) { feature ->
                        Card(
                            onClick = { selected = feature },
                            colors = CardDefaults.cardColors(containerColor = Panel),
                            shape = RoundedCornerShape(16.dp),
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(142.dp)
                        ) {
                            Column(
                                Modifier
                                    .fillMaxSize()
                                    .padding(14.dp),
                                verticalArrangement = Arrangement.SpaceBetween
                            ) {
                                Row(
                                    Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.SpaceBetween
                                ) {
                                    Text(
                                        feature.symbol,
                                        color = Gold,
                                        fontSize = 25.sp
                                    )
                                    Text(
                                        feature.number,
                                        color = Muted,
                                        fontSize = 11.sp
                                    )
                                }
                                Column {
                                    Text(
                                        feature.title,
                                        color = Color.White,
                                        fontSize = 14.sp,
                                        fontWeight = FontWeight.SemiBold
                                    )
                                    Spacer(Modifier.height(4.dp))
                                    Text(
                                        feature.description,
                                        color = Muted,
                                        fontSize = 11.sp,
                                        lineHeight = 16.sp
                                    )
                                }
                            }
                        }
                    }
                }

                Text(
                    "SECURE • CONSENT-BASED • PRIVATE",
                    color = Muted,
                    fontSize = 10.sp,
                    textAlign = TextAlign.Center,
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(top = 12.dp)
                )
            }

            selected?.let { feature ->
                AlertDialog(
                    onDismissRequest = { selected = null },
                    containerColor = Panel,
                    title = {
                        Text(feature.title, color = Gold)
                    },
                    text = {
                        Text(
                            "ဒီလုပ်ဆောင်ချက်ကို အသုံးပြုရန် Receiver ဖုန်းနှင့် ခွင့်ပြုချက်စနစ်ကို ချိတ်ဆက်တည်ဆောက်ရန် လိုအပ်ပါသည်။",
                            color = Color.White
                        )
                    },
                    confirmButton = {
                        TextButton(onClick = { selected = null }) {
                            Text("နားလည်ပြီ", color = Gold)
                        }
                    }
                )
            }
        }
    }
}
