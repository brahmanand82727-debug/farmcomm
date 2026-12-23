/*
 * Copyright 2026 The FarmComm project
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package org.matrix.android.sdk.internal.di

import okhttp3.Dns
import java.net.InetAddress

/**
 * DNS resolver that returns IPv4 (Inet4Address) addresses first, then IPv6 (Inet6Address).
 *
 * Purpose: on cellular SIM networks (Airtel/Jio) where IPv6 egress is missing/blocked but
 * public IPv4 :443 works, this ensures the Matrix client connects via IPv4 first, without
 * requiring Tailscale or any VPN / Gmail login.
 */
internal object Ipv4FirstDns : Dns {
    override fun lookup(hostname: String): List<InetAddress> {
        val all = try {
            Dns.SYSTEM.lookup(hostname)
        } catch (e: Exception) {
            // Fall back to system DNS directly instead of returning empty.
            return try {
                Dns.SYSTEM.lookup(hostname)
            } catch (e2: Exception) {
                return emptyList()
            }
        }
        if (all.isEmpty()) {
            // No IPv4 available (or empty result): fall back to system resolver.
            return try {
                Dns.SYSTEM.lookup(hostname)
            } catch (e2: Exception) {
                emptyList()
            }
        }
        return all.sortedWith(compareBy { if (it is java.net.Inet4Address) 0 else 1 })
    }
}
