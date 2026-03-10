import React from 'react';
import {
  Box,
  Typography,
  Paper,
  List,
  ListItem,
  Chip,
  CircularProgress,
} from '@mui/material';
import { motion, AnimatePresence } from 'framer-motion';
import { format } from 'date-fns';
import {
  School as SchoolIcon,
  Book as BookIcon,
  Business as BuildingIcon,
  Payments as PaymentsIcon,
} from '@mui/icons-material';

const iconMap = {
  school: SchoolIcon,
  book: BookIcon,
  building: BuildingIcon,
  payments: PaymentsIcon,
};

const Message = ({ message }) => {
  const isBot = message.type === 'bot';
  const isError = message.type === 'error';

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.3 }}
    >
      <Box
        sx={{
          display: 'flex',
          justifyContent: isBot ? 'flex-start' : 'flex-end',
          mb: 2,
          mx: 2,
        }}
      >
        <Box sx={{ maxWidth: '70%' }}>
          <Paper
            elevation={1}
            sx={{
              p: 2,
              bgcolor: isError
                ? 'error.light'
                : isBot
                ? 'grey.100'
                : 'primary.main',
              color: isBot || isError ? 'text.primary' : 'white',
              borderRadius: 3,
              borderTopLeftRadius: isBot ? 0 : 3,
              borderTopRightRadius: isBot ? 3 : 0,
            }}
          >
            <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
              {message.content}
            </Typography>

            {message.suggestions && (
              <Box sx={{ mt: 2 }}>
                <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1 }}>
                  You can ask me about:
                </Typography>
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                  {message.suggestions.map((suggestion, index) => {
                    const Icon = iconMap[suggestion.icon];
                    return (
                      <Box
                        key={index}
                        sx={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: 1,
                          color: 'text.secondary',
                        }}
                      >
                        <Icon fontSize="small" />
                        <Typography variant="body2">{suggestion.text}</Typography>
                      </Box>
                    );
                  })}
                </Box>
              </Box>
            )}
          </Paper>
          <Typography
            variant="caption"
            color="text.secondary"
            sx={{ ml: 1, mt: 0.5, display: 'block' }}
          >
            {format(message.timestamp, 'h:mm a')}
          </Typography>
        </Box>
      </Box>
    </motion.div>
  );
};

const MessageList = ({ messages, isLoading }) => {
  return (
    <Box sx={{ flex: 1, overflowY: 'auto', py: 2 }}>
      <AnimatePresence>
        {messages.map((message) => (
          <Message key={message.id} message={message} />
        ))}
        {isLoading && (
          <Box
            sx={{
              display: 'flex',
              justifyContent: 'flex-start',
              mb: 2,
              mx: 2,
            }}
          >
            <Paper
              elevation={1}
              sx={{
                p: 2,
                bgcolor: 'grey.100',
                borderRadius: 3,
                borderTopLeftRadius: 0,
                display: 'flex',
                gap: 1,
              }}
            >
              <CircularProgress size={16} />
              <CircularProgress size={16} sx={{ animationDelay: '0.2s' }} />
              <CircularProgress size={16} sx={{ animationDelay: '0.4s' }} />
            </Paper>
          </Box>
        )}
      </AnimatePresence>
    </Box>
  );
};

export default MessageList;
