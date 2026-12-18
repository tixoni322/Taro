package com.example.tarot.ui.components

import android.content.Context
import android.graphics.BitmapFactory
import android.util.LruCache
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.dp
import com.example.tarot.R
import com.example.tarot.ui.theme.Gold
import com.example.tarot.ui.theme.GoldDark
import com.example.tarot.ui.theme.GoldLight
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

private const val CARD_ASPECT_RATIO = 400f / 680f
private const val CARD_ASSET_DIR = "cards"

private object CardArtCache {
    // В одном раскладе не больше 10 карт; кэш на 16 покрывает запас.
    private val cache = LruCache<String, ImageBitmap>(16)

    fun get(slug: String): ImageBitmap? = cache.get(slug)

    fun put(slug: String, art: ImageBitmap) {
        cache.put(slug, art)
    }
}

private suspend fun loadCardArt(context: Context, slug: String): ImageBitmap? {
    CardArtCache.get(slug)?.let { return it }
    val decoded = withContext(Dispatchers.IO) {
        runCatching {
            context.assets.open("$CARD_ASSET_DIR/$slug.webp").use { stream ->
                BitmapFactory.decodeStream(stream)?.asImageBitmap()
            }
        }.getOrNull()
    }
    if (decoded != null) CardArtCache.put(slug, decoded)
    return decoded
}

/**
 * Иллюстрация карты из колоды Райдера–Уэйта–Смита (1910, общественное достояние).
 * Лежит в assets/cards и работает полностью офлайн.
 */
@Composable
fun CardArt(
    slug: String,
    reversed: Boolean,
    contentDescription: String?,
    modifier: Modifier = Modifier,
) {
    val context = LocalContext.current
    val art by produceState<ImageBitmap?>(
        initialValue = CardArtCache.get(slug),
        key1 = slug,
    ) {
        value = loadCardArt(context, slug)
    }
    val outerShape = RoundedCornerShape(11.dp)
    val innerShape = RoundedCornerShape(9.dp)

    Box(
        modifier = modifier
            .aspectRatio(CARD_ASPECT_RATIO)
            .clip(outerShape)
            .background(
                Brush.linearGradient(
                    listOf(
                        GoldLight.copy(alpha = 0.92f),
                        Gold.copy(alpha = 0.45f),
                        GoldDark.copy(alpha = 0.75f),
                        GoldLight.copy(alpha = 0.72f),
                    ),
                ),
                outerShape,
            )
            .padding(2.dp)
            .background(Color(0xFF0E0920), innerShape)
            .border(1.dp, Color.White.copy(alpha = 0.08f), innerShape),
        contentAlignment = Alignment.Center,
    ) {
        val bitmap = art
        if (bitmap != null) {
            Image(
                bitmap = bitmap,
                contentDescription = contentDescription,
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .fillMaxSize()
                    .clip(innerShape)
                    .graphicsLayer { rotationZ = if (reversed) 180f else 0f },
            )
        } else {
            Icon(
                painter = painterResource(R.drawable.ic_logo),
                contentDescription = null,
                tint = MaterialTheme.colorScheme.primary.copy(alpha = 0.5f),
                modifier = Modifier.size(28.dp),
            )
        }
    }
}
